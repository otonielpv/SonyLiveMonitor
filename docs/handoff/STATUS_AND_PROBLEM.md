# Sony a6000 · SmartRemote「STA 模式 + SSDP 广播」交接说明

## 1. 目标
给 Sony a6000（ILCE-6000，固件 3.21，Android 2.3.7 / API 10，**无 root**）的 SmartRemote APK（包名 `mod.sony.imaging.app.srctrl`，基于 4.30 版）打 smali 补丁，使相机支持两种网络模式可选：
- **P2P（Wi-Fi Direct）**：原厂行为，正常。
- **STA**：相机作为客户端接入用户路由器（与手机同一局域网），启动 Scalar WebAPI 服务器并广播 **SSDP 设备描述（DD，端口 64321）**，让局域网内手机（SonyLiveMonitor）能通过 SSDP 发现相机并访问 WebAPI。

## 2. 当前状态
- **P2P 模式：正常**。选 P2P → 日志 `ssdp enqueueStartServer ret:1`、`wsController.start ret:1`、`notifyStatus`，SSDP 工作。
- **STA 模式：致命**。选 STA（Keep current Wi-Fi）→ 相机 Wi-Fi 连上后约数秒**整机重启（hard reboot）**；重启后 8099 日志服务随进程消失，内存日志全部丢失，拿不到业务轨迹。

## 3. 已解决（历史坑，勿重犯）
1. **老 dalvik dexopt 拒绝 `static synchronized` 方法**（flags 0x29）：报 `Bogus method access flags 29`、`Trouble with direct methods`、`Byte swap + verify failed`，整个 APK 装不上。→ 日志类禁用 synchronized，改「队列 + 单写线程」（`_slog_patch.py` 的 `SLog$Writer`）。
2. **内存日志 HTTP 服务 8099**：`serve()` 的 socket 未设超时且 accept 单线程，一个「连上但不发数据」的连接会永久阻塞整个服务。→ L3 已加 `setSoTimeout(3000)`。
3. **跨类访问 private 字段**导致 `(log error)`。→ `SLog$Writer.buffer` 改 `public`。
4. **STA 触发链断点**：`WIFI_STATE_ENABLED` 广播在 `handleWifiStateChanged` 里被 `isEnableActionFiltered` 过滤，`connectStaPhase2` 从未被调用 → STA 卡死在「开完 Wi-Fi」后无后续。→ L4 在 `pswitch_0`（ENABLED 分支）最前插入 STA 快速通道：无视过滤标志、清标志、直接调 `connectStaPhase2`。

## 4. 当前故障（本次要解决的重点）
L4 之后，STA 复现即**整机重启**。证据见 `evidence/reboot_window_appstart_to_crash.log`（`adb logcat -v threadtime` 流式捕获，重启切断连接）：
- `00:03:22` app(pid 979) 启动，FakeFragment / SRCtrlRootState 正常 `booted`。
- `00:03:23.139` `VFY: unable to resolve static field 14485 (staPhaseB) in SRCtrlRootState`。
- `00:03:27.243/244` 最后两条：`I GraphicsHAL: [signal][93] 435`（pid 979 → 系统服务 435），随即重启。
- **无 Java 异常栈、无 FATAL、无 kernel panic**（相机无 `/proc/last_kmsg`，无 root）。
- 重要：本项目的 SLog **只写内存缓冲、不写 logcat**，因此 logcat 里没有任何 "SR:" 业务日志；加上重启后 8099 消失，等于当前**完全没有业务运行时轨迹**——这是最大障碍。

## 5. 疑点 / 待验证假设
1. STA 路径 `startStaServices()` 伪造 `WifiP2pConfiguration`(SSID=`DIRECT-00000`+model) 后调 `handleGroupCreateSuccess()`，内部走 `SsdpDevice.initialize` / `enqueueStartServer` + 原生 `libssdpdevice.so`。**原生层在 STA 网卡上做组播/绑定是否会导致整机重启？**（P2P 下同样代码正常）
2. `SsdpDevice.getIpAddress()` 遍历所有网卡取**第一个 IPv4、不过滤 loopback**（见 `smali_ref/SsdpDevice.smali`）；STA 下多网卡（ath0=STA、ath1=P2P 残留、lo）可能取到错误 IP 传给 native 绑定。
3. `GraphicsHAL: [signal][93] 435` 含义未明：可能是显示模式切换触发（SmartRemote 会切屏幕模式），也可能只是重启前最后一条无关日志。**需判定重启真正触发点。**
4. `VFY: unable to resolve static field staPhaseB` 是否表示字段在最终 dex 中真的缺失（若缺失，`connectStaPhase2` 的 `sget-boolean staPhaseB` 会抛 `NoSuchFieldError`）。build 脚本第 984 行确有声明 `.field private staPhaseB:Z`，需确认是否已进 dex。

## 6. 建议下一步（给接手的 AI）
1. **先恢复可观测性**：让 `SLog.w` 同时镜像到 `android.util.Log`（logcat），或把 STA 关键步骤改用 `android.util.Log`。复现一次，看日志在重启前停在哪一步（`connectStaPhase2` → `StaConnectPoll` → `handleGroupCreateSuccess` → `SsdpDevice.enqueueStartServer` → native）。
2. **二分定位重启源**：STA 下先跳过 `startStaServices`（只启 Wi-Fi），确认不重启；再只启 `wsController`/WebAPI 不启 SsdpDevice；逐步加回，锁定是「SSDP native」还是「WebAPI/显示」导致重启。
3. 核对 `staPhaseB` 字段是否真在 dex；若缺，补 `.field static staPhaseB:Z`。
4. **参考实现**：固件里 `ScalarWebAPIDdService`（系统级 DD 服务，AIDL `com.sony.scalar.lib.webapiddservice.IDdService`）、`WifiSettings`、`ScalarAMarket` 的 Wi-Fi 连接方式；以及 OpenMemories-Tweak 源码。判断 STA 下是否应改为**绑定系统 DD 服务**广播，而非应用内自带 SsdpDevice。

## 7. 代码 / 文件清单
- `code/build_ap_modes.py`：主补丁脚本（smali 级修改：STA 分支、模式对话框、SLog 注入、构建+签名+校验流水线）。**权威补丁逻辑以此为准。**
- `code/_slog_patch.py`：SLog 注入（`SLog` / `SLog$Writer` 队列写线程 / `SLog$Heartbeat` / `SLog$Http` 8099 服务）。
- `code/verify_ap_modes.py`：产物静态校验（DEX token / 签名）。
- `code/SonyLiveMonitor-a6000-apmodes-L4-stahook.apk`：当前 L4 产物（会重启）。
- `evidence/l4_sta_capture.log`：完整 logcat 流式捕获（含重启前后）。
- `evidence/reboot_window_appstart_to_crash.log`：重启前关键窗口（211 行）。
- `smali_ref/SRCtrlRootState.smali`：相机主状态机（较早 rev2 版本，含双网络模式；权威补丁以 `build_ap_modes.py` 为准）。
- `smali_ref/SsdpDevice.smali`、`ServerConf.smali`、`SsdpDeviceJni.smali`：SSDP/DD 库（`getIpAddress`、`startServer`、native 绑定）。

## 8. 构建与验证（云端 Windows + Git Bash）
工具链均在 `D:\Project\SonyCamera\_tools`：JDK17（`jdk/jdk-17.0.16+8`，含 javac/keytool）、android-sdk build-tools 36.0.0（zipalign/dexdump）、apktool 2.9.3（`apktool/apktool.jar`）。
```bash
cd SonyLiveMonitor-git/camera-patches
JDK=D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8/bin
BT=D:/Project/SonyCamera/_tools/android-sdk/build-tools/36.0.0
JAVA_EXE=$JDK/java.exe JAVAC_EXE=$JDK/javac.exe KEYTOOL_EXE=$JDK/keytool.exe \
ZIPALIGN_EXE=$BT/zipalign.exe APKTOOL_JAR=D:/Project/SonyCamera/_tools/apktool/apktool.jar \
python build_ap_modes.py --out <name>.apk
python verify_ap_modes.py <name>.apk
```
安装：相机无 USB adb 常驻，需用户手动开**网络 adb**（端口每次不同、易掉线）；云电脑经 USB 重定向，`adb install` 约 100~130 秒 / 2.5MB；PMCA（`ufu_analysis/Sony-PMCA-RE`）安装对 SSL 代理时序敏感、易失败。**切勿反复盲装**，每次装前想清楚要验证什么。

## 9. 关键约束
- Android 2.3.7（API 10）**老 dalvik**：smali 必须过 dexopt 校验（禁 `static synchronized` 等）。
- **无 root、无 `/proc/last_kmsg`、无持久内核日志**。
- 业务日志靠 app 内 **8099 HTTP 服务**（内存缓冲）；整机重启即丢失。
- 设备在长沙（用户手边），编译与抓日志在云端 Windows（郴州），二者经云 USB 重定向连通、高延迟。
