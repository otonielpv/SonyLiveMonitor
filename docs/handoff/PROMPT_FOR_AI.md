# 给接手 AI 的提示词（直接复制粘贴给它）

---

你是资深 Android 逆向工程 / 嵌入式安全工程师，熟悉 smali 级补丁、老版 dalvik（Android 2.3 / API 10）与相机嵌入式固件。附件是一个未完成项目的交接包（`STATUS_AND_PROBLEM.md` + `code/` + `evidence/` + `smali_ref/`）。请**先完整阅读 `STATUS_AND_PROBLEM.md`**，再动手。

## 任务
Sony a6000 SmartRemote APK 的「STA 模式」补丁：相机作为 Wi-Fi 客户端连上路由器后，应启动 Scalar WebAPI 并广播 SSDP 设备描述（DD，端口 64321），供同局域网手机发现并访问。P2P 模式已正常；**STA 模式选中后相机会整机重启**，这是要解决的核心问题。

## 已知事实（务必尊重，勿重复踩坑）
1. 老 dalvik **拒绝 `static synchronized` 方法**（access flags 0x29），会导致安装期 `Bogus method access flags` / `Byte swap + verify failed`、APK 装不上。任何新增方法都不得使用 `synchronized` 修饰。
2. 业务日志走 app 内 **8099 HTTP 服务 + 内存缓冲**，不写 logcat；**整机重启即丢失**，所以当前拿不到重启前的业务轨迹（见 STATUS 第4节）。
3. 相机**无 root、无 `/proc/last_kmsg`**，拿不到内核层历史。
4. 构建/签名/校验流水线在 `code/build_ap_modes.py`（权威补丁逻辑），日志注入在 `code/_slog_patch.py`；构建与安装命令见 STATUS 第8节。
5. 设备经云 USB 重定向，`adb install` 很慢且端口易掉；安装 1 次要 100~130 秒——**每次安装前必须明确要验证什么，禁止盲装**。

## 你的核心问题
为什么 STA 模式下相机整机重启？重启前 logcat 最后是 `I GraphicsHAL: [signal][93] 435`（pid=app → 系统服务），无 Java 崩溃栈、无 kernel panic。

## 请交付
1. **根因分析**：基于附件证据与代码，给出最可能的重启触发点（列出假设与判据）。重点排查：`startStaServices → handleGroupCreateSuccess → SsdpDevice.enqueueStartServer → libssdpdevice.so` 是否在 STA 网卡上触发原生崩溃；`SsdpDevice.getIpAddress` 选错网卡的影响；`GraphicsHAL` 信号含义；`staPhaseB` 字段是否缺失。
2. **可落地的修复方案**：以 smali 级补丁描述（可对照 `code/build_ap_modes.py` 里现有 patch 函数的写法），包括：如何先恢复可观测性（让 SLog 镜像到 logcat）、如何二分隔离重启源（STA 下分步只启 Wi-Fi / 只启 WebAPI / 再启 SSDP）、以及最终正确的 STA 下 SSDP 广播做法（是否应绑定系统级 `ScalarWebAPIDdService` 的 AIDL `com.sony.scalar.lib.webapiddservice.IDdService`，而非自带 SsdpDevice）。
3. **验证步骤**：用最少真机安装次数验证（给出每步预期日志）。

## 约束
- 只用附件与事实推断，**不要臆造相机平台不存在的 API/字段**；不确定处明确标注「需验证」。
- 输出中文；结论先行；给出具体文件+行号或 smali 片段。
- 不要引入任何需要 root 或新权限的方案。

---

（附：如果它需要更深的固件资料，可提供 `D:\Project\SonyCamera\ufu_analysis\` 下固件解包、以及 `_camera_patch_extract\` 下的完整 baksmali 目录。）
