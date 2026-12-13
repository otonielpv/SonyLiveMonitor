> English version: [`smartremote-4.30-ap-mode-implementation.md`](smartremote-4.30-ap-mode-implementation.md) · [Español](smartremote-4.30-ap-mode-implementation_es.md)

# Smart Remote Control 4.30 — STA_KEEP / P2P 双网络模式补丁

## 范围与结论

本补丁基于仓库中已有的 `camera-patches/SonyLiveMonitor-a6000-avcontent.apk`，**没有修改 stock APK**。用户要求的双网络模式通过相机端 App 启动时的模式选择对话框实现，不依赖 ADB：

| 模式 | 选择项 | 行为 |
|---|---|---|
| `P2P` | `Wi-Fi Direct (P2P)` | 保持原有流程：重启 Wi‑Fi → `setDirectEnabled(true)` → GO 建组 → SSDP/WebAPI 启动 |
| `STA_KEEP` | `Keep current Wi-Fi (STA)` | 不重启 Wi‑Fi、不开 P2P、不建 DIRECT 组；直接复用原有 `handleGroupCreateSuccess()` 启动 SSDP/WebAPI |

**撰写本文档时未做实机验证**（所有结论均来自静态反编译/字节码检查）。**2026-12-13 更新：**补丁构建线经过 A–L7 系列诊断变体迭代（见 [`apmodes-test-matrix.md`](apmodes-test-matrix.md)）；STA 模式已在 `SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` 上真机验证可用。使用 STA 前必须先在相机自带的 Wi-Fi 设置里接入路由器，再启动应用。

## 产物

- `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`（已 zipalign 并签名）
- `camera-patches/build_ap_modes.py`（构建脚本）
- `camera-patches/verify_ap_modes.py`（纯 Python 静态验证脚本）
- `camera-patches/apmodes.keystore`（构建用开发签名库，构建脚本在缺失时生成）
- `camera-patches/SignV1.java`（生成 API 10 兼容 v1/SHA1 签名的辅助程序）

各次构建产物的 SHA-256 记录在 [`apmodes-test-matrix.md`](apmodes-test-matrix.md)。

## 模式切换

每次启动相机端 App，都会先显示一个不可取消的模式选择对话框：

- `Keep current Wi-Fi (STA)`：使用系统 Wi‑Fi 设置里当前已连接的 AP，不建 DIRECT 组。
- `Wi-Fi Direct (P2P)`：走原有 Smart Remote 流程，创建 `DIRECT-xxxx` 热点。

选择后应用会重新进入 `onResume()` 继续初始化。`networkMode` 字段保存在 `SRCtrlRootState` 实例上；`0` 表示未选择，`1` 表示 STA_KEEP，`2` 表示 P2P。对话框点击监听器把从 0 开始的条目索引加 1 后写入该字段，因此第 0 项选择 STA_KEEP，第 1 项选择 P2P。应用进程存活期间不会重复弹窗；进程重启后会再次询问。

STA_KEEP 的前置条件：相机已经通过系统 Wi‑Fi/AP 连接到目标网络，手机与相机在同一 LAN。应用不会扫描、加入或配置 AP。

## 代码改动点

仅修改解码后的两个 smali 文件：

1. `smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali`
   - 新增 `networkMode` 字段与 `setNetworkMode(I)V`：保存本次启动用户选择的模式。
   - 新增 `maybeShowNetworkModeDialog()Z`：未选择时显示模式对话框并返回 `true`；已选择时返回 `false`。
   - 新增 `isStaMode()Z`：读取 `networkMode == 1`。
   - 新增 `startStaServices()V`：构造一个仅供描述文件使用的伪 SSID（`DIRECT-00000` + `model.name`），清除 group-create 过滤标记后直接调用原有 `handleGroupCreateSuccess()`。这样 SSDP 描述写入、`enqueueStartServer()`、`WsController.start()` 全部复用原路径，不复制服务启动代码。
   - `onResume()`：最先调用 `maybeShowNetworkModeDialog()`。未选择时直接返回；选择后继续执行原有流程，并在 `getWifiState()` 检查前分流。STA_KEEP 跳过 `setWifiEnabled(false/true)`，跳到 `:goto_sta_keep` 启动服务后并入原公共收尾。
   - `handleWifiStateChanged()`：STA_KEEP 跳过 `setDirectEnabled(true)`。
   - `handleDirectStateChanged()`：STA_KEEP 跳过 `startGroupOwner()`。
   - `handleGroupCreateFailure()`：STA_KEEP 忽略残留的 P2P 组创建失败广播。
   - `invokeFinishProcess()`：STA_KEEP 不调用 `setDirectEnabled(false)` / `setWifiEnabled(false)`，避免退出时断开用户 AP。
2. `smali/com/sony/imaging/app/srctrl/NetworkModeDialog.smali` 与 `NetworkModeDialog$1.smali`
   - 使用 `AlertDialog` 提供两个选项，并把点击结果写回 `SRCtrlRootState.setNetworkMode()`，然后重新调用 `onResume()`。
3. `smali/com/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription.smali`
   - `getFriendlyName()` 在 P2P `getMyDevice()` 不可用时回退到 `model.name`，避免 STA_KEEP 下描述文件为空。

P2P 模式下所有新增分支均走原有代码，未改动原有 P2P 调用顺序。

## 保留项

输入 APK 中以下内容在输出 APK 中仍然存在并已静态确认：

- Manifest 包名 `mod.sony.imaging.app.srctrl`，versionName `4.30`。
- `/sony/avContent` 注册字符串与两个 SSDP 描述模板 asset。
- `PfBugAvailability.encodeAtPlay()` 字节级恒返回 0，使 `OrbAndroidServiceEx.onBind()` 的反向分支落入注册 `/sony/avContent` 路径（功能恒启用；字段极性为假）。
- `ModelInfo$1` 中只保留 `ILCE-7R`、`ILCE-5000`；`ILCE-6000`、`ILCE-7` 黑名单项仍不存在。
- 原有 DEX 中 `startGroupOwner`、`setDirectEnabled`、`enqueueStartServer` 等调用链仍在。

## 构建

依赖：Python 3、apktool 2.9.3、Java/JRE、`keytool`、`jarsigner`、`zipalign`。脚本默认路径指向本机工具，也可用参数覆盖：

```bash
python camera-patches/build_ap_modes.py \
  --java "/c/Program Files (x86)/ctyun/clink/Mirror/CloudUpdate/jre/bin/java.exe" \
  --apktool "D:/Project/SonyCamera/_tools/apktool/apktool.jar" \
  --keytool "C:/Program Files (x86)/ctyun/clink/Mirror/CloudUpdate/jre/bin/keytool.exe" \
  --jarsigner "D:/HBuilderX/HBuilderX/plugins/amazon-corretto/bin/jarsigner.exe" \
  --zipalign "D:/HBuilderX/HBuilderX/plugins/app-safe-pack/zipalign/zipalign.exe"
```

构建过程使用 `apktool d -r`（保留原始二进制资源和 Manifest），只重建 `classes.dex`，以规避该 APK 的 `styles.xml` 在资源重编译时的 apktool 报错。输出 APK 使用本地生成的开发签名，并由 `SignV1.java` 生成 SHA1 摘要、SHA1withRSA、无 signed attributes 的 v1 签名；已用 `apksigner verify` 通过。

## 验证命令

纯 Python（无需 Java）：

```bash
python camera-patches/verify_ap_modes.py camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk
```

深度 smali 复核（可选）：

```bash
java -jar _tools/apktool/apktool.jar d -r -f -o /tmp/apmodes-check camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk
grep -n "STA_KEEP\|startStaServices\|isStaMode" /tmp/apmodes-check/smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali
```

已完成的静态验证：

- APK 可由 apktool 成功反编译并重新组装为 DEX。
- 输出 APK 已通过 `apksigner verify`（v1/SHA1），package 仍为 `mod.sony.imaging.app.srctrl`。
- `NetworkModeDialog`、`NetworkModeDialog$1`、`maybeShowNetworkModeDialog()`、`networkMode` 等新增符号均已进入 DEX。
- 对话框监听器包含 `const/4 v0, 0x1` / `add-int v0, p2, v0`，确认索引到模式的映射为 `1` / `2`。
- 所有模式分支字符串与原有网络调用链均在 DEX 中。
- `encodeAtPlay()` 仍常量返回 `0`（假），机型黑名单仍不含 a6000 对应项。

## 未验证 / 风险

- **未在 a6000 实机运行**：SSDP 多播、WebAPI 绑定、SSDP 发现、手机端连接均未实测。
- **对话框/生命周期未实测**：模式对话框和“选择后重新进入 `onResume()`”的流程未在 a6000 实机验证。
- **STA 网络接口未实测**：`SsdpDeviceJni.startServer()` 使用的 IP/MAC 选择逻辑来自通用网络接口枚举，未确认在该固件 STA 接口上总能选到正确地址。
- **PfAPI 分支未实测**：`UtilPFWorkaround.isDeviceNameModifyNeeded()` 的实际返回值取决于固件 PfAPI 版本；两种分支均做了兼容处理，但未实机确认 friendly name 结果。
- 相机端 UI 仅限于启动时的模式选择对话框；没有独立的设置页。
- 输出 APK 使用新签名。若相机上已安装旧 avcontent 包（`mod.sony.imaging.app.srctrl`），因签名不同可能需要先卸载再安装。
- 未改手机端 SonyLiveMonitor 源码，也未改 installer 默认 APK 名称；一键安装器仍会安装旧的 avcontent APK。要使用本产物需手动安装或另行调整 installer（本次未做）。

## 安装与回退

安装（PMCA-RE，需把相机设为 USB Mass Storage）：

```bash
pmca-console-v0.18-win.exe install -f "C:\sony-a6000\SonyLiveMonitor-a6000-avcontent-apmodes.apk"
# 或 PMCA-RE 图形界面 Install app 选择该 APK
```

如果 PMCA-RE 因同名不同签名拒绝覆盖，先在相机 **Applications → Application Management** 卸载 `SonyLiveMonitor`，再安装。安装前建议用 ADB 备份当前包：

```bash
adb shell pm path mod.sony.imaging.app.srctrl
adb pull <上面输出的路径> C:\sony-a6000-backup\current-mod-srctrl.apk
```

回退到旧 avContent 补丁：安装仓库中的 `camera-patches/SonyLiveMonitor-a6000-avcontent.apk`（同样可能需要先卸载）。

回退到 Sony stock：使用一键安装器的 **Restore original**，或重新安装 `camera-patches/SmartRemote-a6000-original-v4.30.apk`（包名 `com.sony.imaging.app.srctrl`，可与 mod 包共存）。
