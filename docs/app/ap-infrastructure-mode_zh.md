> English version: [`ap-infrastructure-mode.md`](ap-infrastructure-mode.md) · [Español](ap-infrastructure-mode_es.md)

# 手机端 AP/基础设施模式（第三方路由器 DHCP）适配

## 问题

相机在 P2P 直连模式下地址为 `192.168.122.1`。当它通过 WPS 加入第三方路由器并由 DHCP 获得其它地址时，SSDP 响应（UDP 来源 IP）是正确的新地址，但相机侧描述 XML 中的 `X_ScalarWebAPI_ActionList_URL` 以及 `startLiveview` 返回的流 URL 仍可能写死旧 IP，导致手机端发现后仍向旧地址发请求、拉流失败。

## 手机端改动

- Android：`CameraHostRewriter.kt` 提供纯 JVM helper：
  - `hostOf(url)`：取 URL host；
  - `preferredHost(sourceIp, endpoint)`：SSDP UDP 来源 IP 优先，缺失时回退到当前 `cameraEndpoint` 的 host；
  - `rewriteHost(url, actualHost)`：仅当 URL host 为 `192.168.122.1` 且 `actualHost` 是不同地址时替换 host，保留协议、端口、路径、query、fragment，并给 IPv6 字面量补方括号。其它 URL 一律原样返回。
- Android `SonyCamera.kt`：`discover()` 记录响应数据报的来源 IP；`parseDescription()` 先用它修正 LOCATION，再修正描述 XML 中的 ActionList URL，写入 `cameraEndpoint`/`avContentEndpoint`/`cameraHost`；`startLiveview()` 用 `cameraHost`（或当前 endpoint host）修正返回的流 URL；`locate()` 每次重置缓存 host，避免上一会话的 DHCP 地址污染 P2P 会话。诊断报告增加 `Camera host` 行。
- Android `LiveviewStream.kt` / `MainActivity.kt`：构造流时再传一次 `SonyCamera.cameraHost` 做防御性纠正。
- iOS：`SonyCamera.swift` 新增同名 `CameraHostRewriter`、线程安全的 endpoint/host/model 状态、SSDP M-SEARCH 发现（BSD UDP socket）、描述 XML 解析与同样的 host 修正；`call()` 默认改为当前 endpoint（不再固定编译期常量），新增 `locate()`；`startLiveview()` 修正返回 URL。
- iOS `MonitorViewModel.swift`：拉流前先 `locate()`；HDMI 控制通道同样先发现；创建 `LiveviewStream` 时传入 `SonyCamera.cameraHost`。`LiveviewStream.swift` 在 init 中做同样的防御性纠正。
- 未改动相机侧模板或 `camera-patches`，192.168.122.1 的 P2P 流程保持原样：来源 IP 或 URL host 是旧地址时重写条件不成立，URL 不变。

## 使用方式

1. 在相机上进入 “Ctrl w/ Smartphone”，用 WPS 加入目标路由器（手机与相机在同一网络；若手机管理网络，Android 用 “Connect” 按钮绑定进程网络，iOS 在系统设置里加入同一 WiFi 并允许本地网络权限）。
2. 启动相机端 SonyLiveMonitor（Smart Remote 补丁）时，在 `Network mode` 对话框选择 `Keep current Wi-Fi (STA)`。这样应用不会重建 Wi‑Fi Direct，而是继续使用当前 AP。
3. 打开手机端 App。Android `locate()` 会先 ping 现有 endpoint，再做短 SSDP 发现；iOS 每次监控循环先执行 `locate()`。发现成功后控制 API 与 liveview 都走 DHCP 地址。
4. “Diag” 可查看 `Camera endpoint` / `Camera host`，确认是否已切到新 IP。

## 验证

- Android 单元测试：`cd android && ./gradlew testDebugUnitTest --tests '*CameraHostRewriterTest'`（覆盖端口/路径/query 保留、已正确地址不改、无关 host 不改、来源 IP 优先、endpoint 回退、legacy 来源禁用重写、IPv6 括号）。
- iOS：工程未配置 XCTest target；`CameraHostRewriter` 为纯 Foundation 枚举，可在 Xcode 中直接审阅或用临时 XCTest/swift 脚本按相同用例验证。
- 已安装本地 JDK 17 / Android SDK 36 / Gradle 8.14.3，并执行 Android JVM 单元测试：
  `gradle :app:testDebugUnitTest --tests "com.otoniel.sonylivemonitor.CameraHostRewriterTest" --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" --console=plain`，结果 `BUILD SUCCESSFUL`。
- iOS 无 XCTest target/Xcode 工具链，未执行 iOS 单元测试；仅完成源码审阅。

## 限制

- 依赖相机 SSDP 响应可被手机收到：路由器需允许同网段 UDP 组播 `239.255.255.250:1900`；AP 隔离/客户端隔离会阻断发现。
- LOCATION 跟描述 XML 必须可从手机 HTTP 访问；只改 host，不绕过认证或防火墙。
- 仅替换 `192.168.122.1`。相机若返回其它错误 host（例如厂商另设的固定地址），本改动不会猜测或纠正。
- `cameraHost` 来自 UDP 来源 IP；多网卡/NAT 场景下该地址必须是手机可达的地址。
- 未修改 `startLiveviewWithSize` 之外的返回格式差异：若相机返回对象而非字符串 URL，仍需按现有解析路径处理。
