# 测试矩阵 2026-12-13 —— apmodes STA 补丁线

English version: [apmodes-test-matrix.md](apmodes-test-matrix.md) · [Español](apmodes-test-matrix_es.md)

**当前构建：`camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` —— 真机验证可用（STA + P2P）。**

SHA-256: `d22803e06d3d009f2d9ba54b74f4e291249c29a45182ac819ded3caea81319f9`

## L 系列（rev12+，基于 rev11 K-memlog 之上）

日志架构未变（内存内 SLog 环形缓冲区，通过 `http://<camera-ip>:8099/` 提供）。真机验证抓包见 [`../evidence/device-logs/`](../evidence/device-logs/)。

| 构建 | 变更 | 真机结论 |
|---|---|---|
| L-writerbuf | SLog：队列 + 单一写入线程（旧 dalvik 拒绝 `static synchronized`） | 已废弃 |
| L2-pubbuf | 写入缓冲区改为 public，供跨类访问 | 已废弃 |
| L3-sotimeout | 8099 HTTP 服务加入 `setSoTimeout(3000)` —— 静默连接不再能永久阻塞日志服务 | 已废弃 |
| L4-stahook | STA 快速路径：`handleWifiStateChanged` 的 ENABLED 分支（pswitch_0）清除 action 过滤器并直接调用 `connectStaPhase2` | STA 下**硬重启** —— [`l4-sta-capture.txt`](../evidence/device-logs/l4-sta-capture.txt)，分析见 [`../handoff/STATUS_AND_PROBLEM.md`](../handoff/STATUS_AND_PROBLEM.md) |
| L5-fieldfix | `staPhaseB` 静态字段正确写入 DEX（修复 `VFY: unable to resolve static field 14485 (staPhaseB)`） | 安装正常 |
| L6-ssid | 连接检测要求真实 Wi-Fi SSID，通过 `WifiInfo.getSSID()`（拒绝 `<unknown ssid>` / `<no ssid>` / `""`） | **STA 流程进入 NwWaitingState**：`STA IPv4 found 10.19.3.69` → 伪造 `GROUP_CREATE_SUCCESS` → `ssdp enqueueStartServer ret: 1`（[`l6-sta-capture.txt`](../evidence/device-logs/l6-sta-capture.txt)）。遗留问题：后续再次选择该模式仍可能硬重启相机（重启前出现 GraphicsHAL 信号） |
| **L7-ssidip** | SSID + IP 就绪门控：要求真实 SSID，并将解析出的 IPv4 保存在静态 `staIp` 字段中 | **真机最终可用构建** —— STA 与 P2P 均可使用 |

## 使用要求（STA）

相机必须**在**启动补丁版 Smart Remote **之前**已接入路由器：先在**相机自带的 Wi-Fi 设置**中添加接入点，然后启动应用并选择 **Keep current Wi-Fi (STA)**。若在相机尚未关联前就选择 STA，应用会一直卡在连接画面。

---

# rev11 —— K-memlog（仿 OpenMemories-Tweak 的内存日志）

rev10 真机结论：相机已带 IP 接入路由器（PC 用 curl 访问 http://192.168.1.3:8099/ 由我们的 HTTP 线程应答），但响应为 "(no log yet)" —— **日志文件从未存在：本相机上文件日志从未生效**（4 条路径均静默失败）。UI 仍卡在 P2P 待机画面。

关键参考（用户提供）：OpenMemories-Tweak（ma1co）—— 其 Logger 是纯内存 StringBuffer，任何地方都不写文件；它也在真机上证明 `WifiInfo.getIpAddress()` + `NetworkInfo.isConnected()` 能取到 IP，且仅含 action 的 `Intent("com.sony.scalar.app.wifisettings.WifiSettings")` 可打开相机的 Wi-Fi 设置。

## rev11 变更（日志架构，Tweak 风格）

- SLog 现为内存内环形缓冲区（`SLog$Mem`，StringBuffer，上限 32 KB，同步 append）。完全无文件 I/O —— 写入线程/队列/路径/裁剪全部移除（同时移除了旧裁剪逻辑中一处潜在的寄存器覆写 bug）。
- `http://<camera-ip>:8099/` 直接提供该缓冲区。每次心跳（5 秒）、轮询尝试、对话框选择与阶段切换现在都可通过 curl 观察到。
- 其余与 rev10 相同（NetworkInterface 连接检测、30 秒 WifiSettings 兜底、10 分钟超时、伪造 GROUP_CREATE_SUCCESS 广播）。

## 测试步骤（单次安装）

1. 卸载旧构建，安装 `SonyLiveMonitor-a6000-apmodes-K-memlog.apk`。
2. 启动 → 对话框 → **Connect router (STA)**。
3. 等待约 10 秒，然后从 PC 执行：`curl http://<camera-ip>:8099/`。
   日志会准确显示流程所处位置：
   - `SR: STA IPv4 found - firing GROUP_CREATE_SUCCESS` 作为**最后一行**（心跳继续）→ 广播链挂起（首要嫌疑：NwStandbyState.saveConfiguration 未启用 Direct）→ 下一构建绕过它。
   - `SR: STA waiting DHCP, try #N` 循环 → 相机终究没有 IPv4。
   - 对话框选择后无任何输出 → startStaConnect 路径问题。
4. P2P：原生行为。

SHA-256: 8341a48f5214e2155658d83d32bd0f1129b5cda4a971a8b3b6609363f7e63a0b

安装说明：首个 K 构建失败于 INSTALL_FAILED_DEXOPT —— SLog$Mem.append 将 StringBuffer 寄存器当作 int 源使用（Dalvik 校验器硬失败），且 const/16 0x8000 溢出有符号 16 位（-32768，trim 恒为 true）→ 改为 0x7fff。寄存器索引扫描无法捕捉类型混淆；只有真机 dexopt 能发现。

## 已完成的验证（静态，无真机）

- 最终 APK 重新 baksmali：SLog → SLog$Mem append（w/wDirect），Http readLog → Mem.dump，onResume 中无 Writer.start。
- 寄存器扫描 srctrl 包 275 个方法：0 处违规。
- apksigner V1 校验通过；python verify_ap_modes.py 通过。

rev9 真机结论：相机已关联手机热点（热点显示相机已连接），但应用停留在 STANDBY "Wi-Fi待机..." —— 轮询监视的是 `WifiInfo.getIpAddress()`，该值在本相机上恒为 0，因为 DHCP 运行于原生栈（wlan_tool dhcpcd_ath0），不经过 Android 的 WifiInfo。关联成功；IP 可见性失败。

## rev10 变更

连接检测已替换：StaConnectPoll 现枚举 `NetworkInterface.getNetworkInterfaces()`（跳过 "lo"，任一非回环 Inet4Address 即视为已连接）—— 可识别来自任意 DHCP 源的 IP（Android 或原生 dhcpcd）。Phase B 简化为始终启动轮询。超时 300 次尝试（10 分钟）；WifiSettings（带 ComponentName + try/catch）在第 15 次尝试（30 秒）时打开作为兜底。

## 测试步骤（单次安装）

1. 卸载旧构建，安装 `SonyLiveMonitor-a6000-apmodes-J-ipscan.apk`。
2. 对话框 → **Connect router (STA)**。
3. 预期：相机关联（热点/路由器显示）→ 轮询找到接口 IPv4 → 带路由器 SSID 的 WAITING 画面 → 手机 SSDP 发现。
4. P2P：原生行为。
5. 失败数据：应用存活期间访问 `http://<camera-ip>:8099/`。

SHA-256: 68c2f23e8ab238d352c2af1a591226cfed6bfbbbfd12cb51f60d8e4a4377ac7b

## 已完成的验证（静态，无真机）

- 最终 APK 重新 baksmali：StaConnectPoll 中存在 NetworkInterface/getInetAddresses/isLoopbackAddress；getIpAddress 已完全移除。
- 寄存器扫描 srctrl 包 275 个方法：0 处违规。
- apksigner V1 校验通过；python verify_ap_modes.py 通过。

---

# rev9 —— I-launchfix（已废弃，保留作历史）

rev8 结论：**无冻结** —— AlertDialog$Builder 是冻结来源；商店风格的普通 Dialog + 延迟重入可行。照片证据：rev8 的 STA 永久停留在 STANDBY —— WifiSettings 从未出现。根本原因：商店的 startSettings 执行 `Intent(action).setComponent(ComponentName("com.sony.scalar.app.wifisettings", "...WifiSettingsActivity"))`；我们只传了 action → 解析抛异常 → SafeBroadcastReceiver 吞掉了它 → 轮询从未启动。rev9 = 轮询立即启动；WifiSettings（action + ComponentName + try/catch）在第 15 次尝试；第 150 次致命超时。商店机制已确认：ScalarAMarketStarter（WifiEnabler + showStatus "正在连接SSID:AirStation" + updateConnectionState + startBrowser）**自身并不连接** —— 由系统自动重连到已保存的 AP。

rev8 真机结论：**无冻结** —— AlertDialog$Builder 是冻结来源；商店风格的普通 Dialog + 延迟重入可行。照片证据：rev8 的 STA 永久停留在 STANDBY 画面（"Wi-Fi待机..."）—— 系统的 WifiSettings UI 从未出现。

## rev9 诊断 + 修复

商店机制已确认（ScalarAMarketStarter）：WifiEnabler（仅启用 Wi-Fi）+ 自有进度画面（"正在连接... SSID:AirStation" = showStatus）+ 连接状态接收器 + startBrowser。**商店自身并不连接 —— 一旦 Wi-Fi 开启，由系统自动重连到已保存的 AP。** startSettings() 仅为兜底，其执行 `Intent(action).setComponent(ComponentName("com.sony.scalar.app.wifisettings", "com.sony.scalar.app.wifisettings.WifiSettingsActivity"))` —— 我们只传了 action；解析抛异常，SafeBroadcastReceiver 吞掉了它，轮询从未启动 → 永久待机。

rev9：phase B = IP 检查 → 若有 IP：触发 GROUP_CREATE_SUCCESS；否则立即启动 StaConnectPoll；若仍无 IP，轮询在第 15 次尝试（30 秒）时打开 WifiSettings（action + **ComponentName** + try/catch，记录日志）；第 150 次尝试（5 分钟）致命超时。系统自动重连处理正常情况；仅当不存在已保存配置时才出现图三菜单。

## 测试步骤（单次安装）

1. 卸载旧构建，安装 `SonyLiveMonitor-a6000-apmodes-I-launchfix.apk`。
2. 对话框（普通列表，方向键+OK）→ **Connect router (STA)**。
3. 预期：短暂的 "Wi-Fi待机" → 系统自动连接到已保存 AP（如 AirStation）→ 应用跳转到带路由器 SSID 的 WAITING 画面 → 手机 SSDP。若无已保存 AP：约 30 秒后打开原生 网络设置 菜单（WPS按压/访问点手动设置/热点）—— 在此连接；应用会自动继续。
4. P2P：原生行为，与 avcontent 构建相同。
5. 失败数据：应用存活期间访问 `http://<camera-ip>:8099/`。

SHA-256: d6230d8e6c0f5506d2bb31b26637eebd3196ab6245c878e0037167b1d8e77c75

## 已完成的验证（静态，无真机）

- 最终 APK 重新 baksmali：launchWifiSettings 带显式 ComponentName + try/catch 存在；StaConnectPoll 在第 15 次尝试调用 access$launchSettings；phase B 启动轮询但不启动 UI。
- 寄存器扫描 srctrl 包 275 个方法：0 处违规。
- apksigner V1 校验通过；python verify_ap_modes.py 通过。

## 待解决问题（用户）：模式选择器采用原生 Scalar 菜单 UI

图三（网络设置：WPS按压/访问点手动设置/热点）**就是** com.sony.scalar.app.wifisettings —— 我们的 STA 流程所打开的原生菜单；原生外观已在那里呈现。将**我们的**选择器转换为原生 Scalar 布局需要新的布局资源（在本固件上用 apktool 重建资源风险很高）—— 推迟到 STA 端到端可用之后再处理。
