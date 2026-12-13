# 发布说明

English version: [RELEASE_NOTES.md](RELEASE_NOTES.md) · [Español](RELEASE_NOTES_es.md)

## v0.13

**新增**

- Android HUD：Wi-Fi 一栏现在会显示相机信道以及附近有多少网络与之重叠，例如
  `wifi -52 dBm (good) | ch 6 (3 nearby) | link 65 Mbps`。a6000 每次开启热点时都会在信道 1、6、11 中随机选择，
  如果撞上拥挤的信道，重新打开相机上的 SonyLiveMonitor 即可换一个（#5）。附近网络数量取自手机最近一次
  Wi-Fi 扫描，需要位置权限（与地理标记所用权限相同）；未授权时只显示信道。iOS 不暴露这类信息。
- 项目已被收录到 PMCA-RE RELOADED Projects 页面（#4）。

**下载**

- `SonyLiveMonitor-Installer-v0.13-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.13-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.13-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.13.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.13-unsigned.ipa` —— iOS/iPadOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用。

## v0.12

**修复**

- Android：在全面屏（edge-to-edge）设备（Android 15+）上，UI 不再被相机挖孔或导航栏遮挡。相册中，
  操作按钮与下载对话框避开系统栏，缩略图按可用宽度自适应（#2，感谢 @KennyMusterer，见 #3）。
- Android 实时取景：HUD、曝光表、视频构图与可拖动快门都会避开显示挖孔。沉浸模式下系统栏保持隐藏，
  因此不会为其保留永久边距。

**下载**

- `SonyLiveMonitor-Installer-v0.12-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.12-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.12-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.12.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.12-unsigned.ipa` —— iOS/iPadOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用。

## v0.11

**新增**

- 新增可选的 `Video: HDMI` 输入源。Android 通过 USB-OTG 接受标准 HDMI 转 UVC 采集设备；USB-C iPad
  使用 AVFoundation 外接相机支持。iPhone 刻意排除在外。
- HDMI 提供低延迟画面，同时索尼 Wi-Fi 仍并行可用，用于曝光控制、触摸对焦、快门事件和存储卡访问。
- HDMI 链路同样只保留最新一帧，并沿用既有的旋转、镜像、网格、曝光表、对焦峰值与 HUD 处理。

**修复与兼容性**

- 补上了缺失的连拍/驱动模式控制，并在修改设置前取消触摸对焦，对索尼临时返回的
  `Not Available Now` 采用有界的重试。
- 驱动模式现遵循索尼基于对象的 API 格式，可在 A6300 等兼容机型上启用。A6000 会收到一条具体的
  不兼容说明，其他机型在被索尼拒绝时会收到准确的当前模式/状态消息。
- 即使常用的 A6000 地址能够响应，现在也会运行相机型号探测，使机型相关的兼容性消息不依赖一次失败的
  直连。
- 能力列表保持"缺失不阻断"（fail-open）：即使某些可用命令不在 `getAvailableApiList` 中，补丁版索尼
  相机应用仍可使用已验证可用的命令。

**A6000 的重要限制**

- 有线视频需要相机的 micro-HDMI 输出、一张 HDMI 采集卡以及移动设备端的 USB OTG/USB-C。相机的
  Multi/Micro USB 接口不是视频输出。
- HDMI 只提供预览帧。相机控制仍走索尼 Wi-Fi；iPhone 被排除，因为该 UVC 输入路径在 iPhone 上不可用。
- A6000 的 API 不提供可下载的视频路径，因此相机上录制的视频无法保存到手机应用或由其下载。
- A6000 处于视频模式/录制时远程触摸对焦不可用；请改用相机自身的视频自动对焦设置（如 AF-C）。
- A6000 不开放远程连拍/驱动模式控制。应用现在会直接说明这一点，而不是显示索尼笼统的
  `Not Available Now` 错误。

**下载**

- `SonyLiveMonitor-Installer-v0.11-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.11-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.11-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.11.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.11-unsigned.ipa` —— iOS/iPadOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用。

## v0.10

**新增**

- **Android 与 iOS 上的原始 JPEG 和索尼 ARW 下载支持可选 GPS 元数据。** 拍摄前开启 `Location`；应用
  维护一份私有的滚动位置历史，并将其与相机拍摄时间匹配。
- 单一的索尼 `getEvent(true)` 监听器现在能检测物理快门和应用内快门释放（`StillCapturing`/`StillSaving`），
  并在那一刻定格手机最新位置。同一事件流还会更新 ISO、快门速度、光圈、对焦、闪光灯、定时、白平衡、
  曝光补偿、模式和变焦，取代原先每秒一次的相机轮询。
- JPEG 图像数据原样复制，不缩放、不重压缩。ARW 文件写入标准 GPS IFD，RAW 载荷的每个原始字节保持
  不变。
- 下载先写入临时文件，只有元数据写入成功后才落盘为最终文件。没有匹配位置的照片按原样保存并给出
  警告。

**兼容性与验证**

- 拍摄时间按五分钟窗口匹配。匹配器还能处理把本地墙上时间标成 UTC 的旧款索尼相机，避免相机与手机
  显示同一时间却得出错误结果。
- 在真机索尼 a6000 上端到端验证，照片同时来自物理快门和应用内快门。全分辨率 6000 x 4000 JPEG
  保留了原始压缩图像数据，匹配的 JPEG/ARW 对写入同一组标准 GPS 坐标，且不改动 RAW 图像载荷。

**隐私与范围**

- 位置功能需用户主动开启，只有启用该功能时才请求权限。
- 应用不再使用时即停止记录位置。超过 24 小时的采样会被丢弃，且永远不会离开手机。
- 相机卡上的文件只读，绝不会被就地写入地理标记。

**说明**

- 拍照前开启 `Location`，并保持手机定位服务可用。已有照片只有当拍摄时间落在应用记录的位置历史范围
  内时才能匹配。
- GPS 元数据保存的是坐标（以及可用时的高度/时间），不是可读的地名。Lightroom 等应用可以显示这些
  坐标或做逆地理编码。
- 相机端补丁 APK 无变化。重新发布安装器是为了让每个可下载资源在同一 release 下保持齐全。

**下载**

- `SonyLiveMonitor-Installer-v0.10-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.10-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.10-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.10.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.10-unsigned.ipa` —— iOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用。

## v0.9

**修复**

- **iOS 长时间会话更稳定** —— 实时取景帧和 HTTP 分块不再把临时 Foundation、UIKit 与 ImageIO 对象
  保留到监视线程生命周期结束，而是持续释放。仪表更新与视频更新合并处理，UI 临时卡顿也不会积压队列。
- **Android 与 iOS 安全停止与恢复** —— 每次监视运行都有唯一的 generation，并显式跟踪自己拥有的流。
  切到后台、打开相册或快速返回时，不会再有旧的 socket 和渲染线程与新会话并存。
- **更低开销的对焦峰值** —— iOS 现在复用全分辨率 Sobel 缓冲并使用 32 位梯度；Android 使用紧凑的
  亮度与梯度缓冲。两个平台都以约 8 fps 采样峰值检测，同时实时取景保持正常帧率，降低分配压力、内存
  带宽与发热。
- **iOS 流解析更快** —— 分块 HTTP 数据直接从 socket 缓冲追加，避免每个分块额外分配一次临时 `Data`。

**说明**

- 网格与曝光表保持原有质量。对焦峰值仍以全图像分辨率运行；只是刷新节奏变了。
- 相机端补丁 APK 无变化。重新发布安装器是为了让每个可下载资源在同一 release 下保持齐全。

**下载**

- `SonyLiveMonitor-Installer-v0.9-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.9-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.9-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.9.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.9-unsigned.ipa` —— iOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用。

## v0.8

**新增**

- **Windows、macOS 与 Linux 一键桌面安装器** —— 给相机打补丁不再需要命令行、Python、PMCA-RE 或
  ADB。让相机以 *Mass Storage* 模式连接，按下 **Install on camera**，完成。安装器自动检测相机、显示
  型号并处理全过程，包括重启进入应用安装模式。
- **一键还原** —— 安装器内置索尼原版 *Smart Remote Control*（v4.30），用 **Restore original** 一键重装。
  离线即可完成，不需要你自己的备份。补丁应用使用不同的包名，两个应用可在相机上共存，由你决定打开
  哪一个。
- **就地更新** —— 在已有安装上运行新版安装器会直接替换。应用已在相机上时，按钮显示为
  *Update / reinstall*。
- **可选 ADB 备份** —— 复选框仍能把 APK 从*你的*相机保存到磁盘，并自行发现相机在网络中的 IP。
- **英文 README 与全新快速安装指南**
  ([`docs/installer-guide.md`](getting-started/installer-guide.md))。西班牙语 README 移至
  `README_es.md`；手动分步指南不变，仍是出问题时的参考。

**说明**

- 在真机 a6000 上端到端验证：检测、安装与还原。
- 安装器文件名现在带版本号（例如 `SonyLiveMonitor-Installer-v0.8-windows.exe`），该版本号始终是它
  安装的相机应用的版本。
- 安装器自成一体：相机 APK 内置于其中，无需联网即可工作。请使用与手机应用同一 release 的安装器。
- 二进制文件未做代码签名。Windows SmartScreen 会显示警告（*More info → Run anyway*）；macOS 首次
  使用请右键 → *打开*。Linux 上先执行 `chmod +x`，USB 访问可能需要 `sudo` 或 udev 规则。
- 本 release 中手机应用无变化。

**下载**

- `SonyLiveMonitor-Installer-v0.8-windows.exe` —— 桌面安装器（Windows）。
- `SonyLiveMonitor-Installer-v0.8-macos.dmg` —— 桌面安装器（macOS）。
- `SonyLiveMonitor-Installer-v0.8-linux` —— 桌面安装器（Linux）。
- `SonyLiveMonitor-v0.8.apk` —— Android 手机应用。
- `SonyLiveMonitor-v0.8-unsigned.ipa` —— iOS，用 AltStore 侧载。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，由安装器替你安装
  （**不要**装到手机上）。
- `SmartRemote-a6000-original-v4.30.apk` —— 索尼原版相机应用，需要时可手动还原。

## v0.7

**新增**

- **Android 与 iOS 镜像预览** —— 实时监视器现在可以水平翻转，方便自拍/vlog。只影响手机预览，
  不影响相机录制。对焦峰值跟随镜像画面，触摸对焦坐标在任何屏幕旋转下都保持准确。
- **可缩放的分页控制面板** —— 面板拆分为 *Camera*、*View* 与 *App* 三组，不再一次展示全部控件。
  记住所选标签页，布局继续在竖屏与横屏间自适应。
- **现代化控件设计** —— 紧凑的圆角卡片、分段式标签选择器、清晰的绿色激活态和圆形悬浮快门取代
  旧的平台按钮。每个标签页预留相同面板尺寸，切换分组时实时取景画面不再改变大小。

**说明**

- 镜像模式与所选控件标签页在各设备上独立持久化。
- 本次更新只改动 Android 与 iOS 手机应用。用于相册浏览与 RAW 支持的相机端补丁 APK 无变化。

**下载**

- `SonyLiveMonitor-v0.7.apk` —— Android 手机应用。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （用 PMCA-RE 装到**相机**上，不要装到手机上）。
- `SonyLiveMonitor-v0.7-unsigned.ipa` —— iOS，用 AltStore 侧载。

安装指南见 [install guide](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md)。

---

## v0.6

**改进**

- **Android 与 iOS 上更锐利的对焦峰值** —— 边缘高亮现在是约 1px 的细线，更接近相机自带的峰值显示，
  而不是粗色带。边缘检测以全分辨率运行并只保留每条边缘的脊线（非极大值抑制），颜色不同的区域之间
  柔和的失焦过渡不再被标出。结果更精确、更少噪点。

**说明**

- 灵敏度阈值针对全分辨率处理重新校准；低/中/高档位行为与之前一致，但对什么算合焦边缘更挑剔。
- 本次更新只改动 Android 与 iOS 手机应用。用于相册浏览与 RAW 支持的相机端补丁 APK 无变化。

**下载**

- `SonyLiveMonitor-v0.6.apk` —— Android 手机应用。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （用 PMCA-RE 装到**相机**上，不要装到手机上）。
- `SonyLiveMonitor-v0.6-unsigned.ipa` —— iOS，用 AltStore 侧载。

安装指南见 [install guide](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md)。

---

## v0.5

**新增**

- **Android 与 iOS 从相机存储卡删除照片** —— 在 *Camera card* 中选择一张或多张照片，或打开单张照片，
  经明确确认后永久删除。只有相机报告支持 `deleteContent` 时才显示该按钮。

**说明**

- 删除照片会同时移除相机卡上关联的文件，且不可撤销。相机拒绝删除的受保护文件会留在卡上。
- 本次更新只改动 Android 与 iOS 手机应用。用于相册浏览与 RAW 支持的相机端补丁 APK 无变化。

**下载**

- `SonyLiveMonitor-v0.5.apk` —— Android 手机应用。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化
  （用 PMCA-RE 装到**相机**上，不要装到手机上）。
- `SonyLiveMonitor-v0.5-unsigned.ipa` —— iOS，用 AltStore 侧载。

安装指南见 [install guide](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md)。

---

## v0.4

**新增**

- **Android 与 iOS 对焦峰值** —— 边缘高亮完全在手机上由实时取景帧计算，因此同样适用于老式手动
  对焦镜头，也不需要再给相机应用打补丁。控件提供红、黄、白三种高亮，以及低、中、高灵敏度。
- 峰值设置在各设备上独立记忆。处理在降分辨率掩码上进行并限频，以保持低延迟、只渲染最新帧的策略。
**修复**

- **Android 与 iOS 照片查看器平移** —— 拖动放大后的图像现在按预期速度跟手，并在图像真实边缘停下，
  不再有阻尼感或照片飘出屏幕。
- Android 改用图像矩阵实现捏合缩放，手指下方的点保持稳定，避免在 Oppo A5 等设备上出现手势抖动。

**说明**

- 对焦峰值完全在手机应用中运行。原生 Smart Remote 相机应用即可使用，无需重装或更新相机端补丁 APK。

**下载**

- `SonyLiveMonitor-v0.4.apk` —— Android 手机应用。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用，无变化，用于相册
  浏览/RAW 支持（用 PMCA-RE 装到**相机**上，不要装到手机上）。
- `SonyLiveMonitor-v0.4-unsigned.ipa` —— iOS，用 AltStore 侧载。

安装指南见 [install guide](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md)。

---

## v0.3

**新增**

- **HUD 链路健康监视** —— HUD 第二行告诉你低 fps 是 WiFi 链路还是相机造成的，并按颜色区分
  （绿 / 黄 / 红）。Android 显示 WiFi RSSI（dBm）与链路速率；iOS（Apple 屏蔽了 RSSI）显示基于帧间隔
  与丢帧的链路健康估计。
- **相机诊断** —— *Diagnostics* 按钮生成可分享的报告，列出所连相机支持的接口，Android 与 iOS 均有。
  方便在未验证机型上测试的用户。
- **相机能力检测** —— 应用读取相机可用的 API，隐藏机身真正不支持的控制，从而在不同索尼机型
  （a6000、a6300 等）上表现更好。

**修复**

- **a6000 回归**：变焦、触摸对焦和 *Camera card* 按钮可能消失——a6000 报告的 API 列表不完整，这些
  方法现在始终假定可用（各自原本就有安全的失败处理）。

**说明**

- *Camera card* 按钮在所有相机上都会出现，但浏览 SD 卡和下载 RAW 只有在使用补丁相机应用
  （`SonyLiveMonitor-a6000-avcontent.apk`，经 PMCA-RE 装到相机上）时才可用。变焦和触摸对焦配合原生
  Smart Remote 也能用。

**下载**

- `SonyLiveMonitor-v0.3.apk` —— Android 手机应用。
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` —— 相机端补丁应用
  （用 PMCA-RE 装到**相机**上，不要装到手机上）。
- `SonyLiveMonitor-v0.3-unsigned.ipa` —— iOS，用 AltStore 侧载。

安装指南见 [install guide](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md)。

---

## v0.2

**新增**

- **相机存储卡相册** —— 在应用内浏览相机 SD 卡（包括用物理快门拍的照片），带全屏查看器（捏合缩放、
  滑动切换）。
- **JPEG / RAW 下载到手机** —— 单选或多选，居中进度对话框阻塞屏幕直到完成。
- **iOS 对齐** —— 整个相册 + 下载流程移植到 iOS 应用。

相册/RAW 功能**需要**补丁相机应用（开启 `avContent`）。

---

## v0.1

- 首个版本：面向索尼 a6000 的低延迟无线实时取景监视器（Android + iOS），带 HUD、网格、曝光表、
  相机控制、触摸对焦、电动变焦和可拖动的悬浮快门。
