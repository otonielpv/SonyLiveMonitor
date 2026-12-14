# SonyLiveMonitor

面向**索尼 a6000**（及其他支持 Sony Camera Remote API 的相机）的低延迟无线监视器——Imaging Edge 的轻量替代品。

手机上的实时取景**在相机录制视频时依然保持运行**，并可在应用内直接访问相机 SD 卡：浏览照片，把 JPEG **或 RAW/ARW** 原片直接拉到手机。

*[English](README.md) · [Léeme en español](README_es.md)*

---

## 快速开始

**1. 给相机打补丁** —— 下载安装器，用 USB 连接相机，按一个按钮即可。无需命令行、无需 Python、无需配置 PMCA-RE。

| 系统 | 文件 |
|---|---|
| Windows | `SonyLiveMonitor-Installer-vX.Y-windows.exe` |
| macOS | `SonyLiveMonitor-Installer-vX.Y-macos.dmg` |
| Linux | `SonyLiveMonitor-Installer-vX.Y-linux` |

**2. 安装手机应用** —— Android 安装 `SonyLiveMonitor-vX.Y.apk`，或用 Xcode 构建 iOS 应用。

**3. 连接** —— 在相机上打开 *Applications → SonyLiveMonitor*，手机加入相机的 `DIRECT-xxxx:ILCE-6000` Wi-Fi。

所有文件见
[Releases 页面](https://github.com/otonielpv/SonyLiveMonitor/releases/latest)。

📖 **[快速安装指南](docs/installer-guide.md)** —— 从这里开始。
🔧 **[手动安装指南](docs/a6000-live-monitor-guide.md)** —— 每一步的手动操作与故障排查。

> ⚠️ 替换相机内置应用依赖逆向工程工具，不是索尼官方方法。该操作可逆：安装器内置索尼原版应用，一键即可还原。风险自负。

---

## 组件

| 部件 | 运行位置 | 说明 |
|---|---|---|
| **桌面安装器** (`installer/`) | Windows / macOS / Linux | 通过 USB 检测相机并安装补丁版 Smart Remote |
| **补丁版 Smart Remote** (`camera-patches/`) | 相机上 | Smart Remote 开启 `avContent`，并新增启动时**网络模式选择对话框**——Wi-Fi Direct（P2P，原生热点）或 STA（相机接入你的路由器）；相册浏览与 RAW 下载由此可用 |
| **Android 应用** (`android/`) | Android 手机 | 主监视器。真机 a6000 验证：约 25 fps，帧龄约 5 ms |
| **iOS 应用** (`ios/`, SwiftUI) | iPhone | Android 应用的完整移植 |
| **Python 原型** (根目录) | 桌面 | 用于诊断与开发 |

> **相机补丁源码。** 本仓库仅包含补丁的**构建脚本**（`camera-patches/build_ap_modes.py`、`_slog_patch.py`、`verify_ap_modes.py`、`SignV1.java`），需在你自备的索尼 Smart Remote Control 副本上运行。真机验证过的补丁产物与完整逆向笔记维护在作者仓库：<https://github.com/xRetia/SonyLiveMonitor>。本仓库不再分发任何索尼二进制。

---

## 功能

- **全屏实时取景**，带 HUD（fps、帧龄、丢帧数）。Android 上第二行显示相机 Wi-Fi 信号、信道及附近重叠网络数量。
- **可选有线 HDMI 监视**（Android USB-OTG 与 USB-C iPad）：相机 Micro-HDMI Type-D 输出经 UVC 采集卡接入，在应用内选择 `App > Video: HDMI`。Wi-Fi 可保持连接用于相机控制。
- **录制时实时取景不中断** —— 按相机上的 MOVIE 键或从应用开始录制，手机持续监视。
- **曝光表** 由实时取景画面计算：亮度直方图、相对中间灰的 EV 偏差、过曝/欠曝比例。（索尼 API 不暴露相机内部测光。）
- **对焦峰值**（focus peaking）由手机端计算，颜色与灵敏度可调——全手动镜头同样可用。
- **构图网格**：三分法、三分法+对角线、中心十字。
- **相机控制**：ISO、快门、光圈、EV 补偿、白平衡、驱动模式、闪光灯、定时、电动变焦与快门释放。可选值按模式拨盘实时向相机查询。a6000 不开放远程连拍/驱动选择，应用会如实提示该限制。
- **触摸对焦**：点击画面（`setTouchAFPosition`，需相机暴露该接口）；a6000 录像时不提供。
- **镜像预览**：自拍时镜像显示。只变换预览画面——录制文件永不错翻转——镜像开启时触摸对焦自动换算。
- **分页控制面板**（`Camera`、`View`、`App`），保持实时取景尺寸稳定；记住最后使用的标签页。
- **相机存储卡相册**（`avContent`）：浏览 SD 卡全部内容，包括用物理快门拍的照片。分页缩略图、全屏查看器支持捏合缩放与滑动切换。
- **下载 JPEG 或 RAW/ARW**：支持多选、进度对话框、可选保存目录。始终是显式操作。
- **可选的手机 GPS 地理标记**，适用于全分辨率 JPEG 与索尼 ARW。拍摄前开启 `Location`。连接期间，物理快门或应用内快门释放的瞬间，索尼相机事件会定格手机最新位置；下载文件按拍摄时间匹配并写入标准 GPS 元数据，不缩放、不重压缩图像数据。相机卡上的文件永不被修改；没有匹配到近期位置时下载文件保持原样。
- **从存储卡删除**，带二次确认（相机报告支持该 API 时）。
- **自动重连**，包括重新绑定当前 Wi-Fi。

Android 保存到 `Download/SonyLiveMonitor`；iOS 保存到「文件」应用中的 *Sony Live Monitor*。两者都可以指定自定义目录。

### STA 模式——相机接入你的 Wi-Fi 网络

补丁版 Smart Remote 启动时会出现网络模式选择：**Wi-Fi Direct（P2P）**——原生行为，相机广播自己的 `DIRECT-xxxx` 热点——或**沿用当前 Wi-Fi（STA）**，相机以客户端身份接入现有路由器，手机与它在该网络内通信。STA 模式让高要求的拍摄场景成为可能：

- **对抗城市信号干扰。** 相机内置热点功率小，市区 2.4G 频段拥挤，远程图传卡顿甚至连不上。在相机与手机之间加一台双频路由器：相机连 2.4G（穿墙与距离更好），手机连 5.8G（干净、带宽高）。路由器把两段链路隔开，各自占用更好的频段。
- **摇臂与航模。** 相机可以挂在摇臂、航模等手机跟不上去的位置，链路由大功率 Wi-Fi 基站承载——原生热点做不到。
- **片场多机位。** 一台大功率路由器覆盖整个片场；每台相机都跑补丁版 Smart Remote 的 STA 模式，同一网络内的每台手机管理自己的相机——一张网统一管理所有机位。

> ⚠️ **注意：** STA 模式要求相机已经接入路由器。必须先在**相机自带的 Wi-Fi 设置**里添加接入点，再启动补丁版 Smart Remote 并选择 STA。如果相机还没连上网就选 STA，会一直停在连接画面。

### HDMI 有线取景设置

相机的 Micro/Multi-USB 接口不输出视频。请使用以下链路：

`相机 Micro-HDMI Type-D -> HDMI 线 -> UVC 采集卡 -> USB-C/OTG 设备`

把 `HDMI Info. Display` 设为 `Off` 以获得干净画面，HDMI 输出先设为 1080p 以兼容最多的采集卡。Android 需要 USB host/OTG。苹果设备要求运行 iPadOS 17 或更高版本的 USB-C iPad；iPhone 不支持。采集卡只提供视频，需要 ISO、对焦、快门与相册控制时请保持相机 Wi-Fi 连接。

---

## 工作原理

**Smart Remote Control** 模式下，补丁版相机应用暴露 JSON-RPC API——既可以来自相机自己的 Wi-Fi Direct 热点，也可以（STA 模式）来自它接入的路由器网络。SSDP 发现返回相机真实地址，应用会把广告中遗留的 `192.168.122.1` 主机改写掉（见
[ap-infrastructure-mode.md](docs/ap-infrastructure-mode.md)）。应用流程：

1. 通过 SSDP 发现端点（或直接用 `http://192.168.122.1:8080/sony/camera`）。
2. 调用 `startRecMode` + `startLiveview` 获取流地址。
3. 在专用线程上用裸 socket（`TCP_NODELAY`）读取 JPEG 帧流，**只保留最新一帧**——过期帧直接丢弃而非排队，这正是避免延迟累积的关键。
4. 渲染时在屏幕上显示帧龄与丢帧计数。

---

## 从源码构建

### Android

```
cd android
gradle :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

附着在 `v*` 标签上的发布 APK 使用稳定签名密钥，允许覆盖升级。需要配置以下 GitHub Actions secrets：
`ANDROID_KEYSTORE_BASE64`、`ANDROID_KEYSTORE_PASSWORD`、`ANDROID_KEY_ALIAS`、
`ANDROID_KEY_PASSWORD`。

> 妥善保管该密钥。密钥丢失或更换后，Android 会要求先卸载旧版。早期以 `debug` 签名发布的 APK 签名不同，安装首个稳定版之前也需要卸载一次。

### iOS

在 Xcode 中打开 `ios/SonyLiveMonitor.xcodeproj`，在 *Signing & Capabilities* 设置签名 Team，选择你的 iPhone 运行。免费账号首次安装需在手机上信任描述文件（*设置 → 通用 → 设备管理*）。

### 桌面安装器

见 [`installer/README.md`](installer/README.md)。注意 PMCA-RE **不能** pip 安装，必须克隆：

```
git clone --branch v0.18 https://github.com/ma1co/Sony-PMCA-RE.git installer/pmca-re
pip install -r installer/requirements.txt
python installer/installer.py
```

### Python 原型

```
pip install -r requirements.txt
python monitor.py
```

| 参数 | 说明 |
|---|---|
| `--endpoint URL` | 跳过 SSDP 发现（启动更快） |
| `--size L` | 相机支持时请求更大的实时取景 |
| `--scale 2` | 窗口缩放倍数（默认 2x） |
| `--no-hud` | 隐藏 fps/延迟悬浮层 |

按 `q` 或 `ESC` 退出。

- `sony_camera.py` —— SSDP 发现与 JSON-RPC API 客户端。
- `liveview_stream.py` —— 实时取景容器解析，采用「只保留最新帧」策略。
- `monitor.py` —— 显示窗口与性能 HUD。

---

## iOS 差异

- 使用前必须在 *设置 → Wi-Fi* 手动加入相机的 `DIRECT-xxxx` 网络；iOS 无法程序化加入。应用中的 **Wi-Fi** 按钮会显示操作说明。
- iOS 首次使用会请求**本地网络**权限——必须允许，否则相机不可达。

---

*SonyLiveMonitor 是独立项目，与索尼无隶属或背书关系。"Sony"、"a6000" 是其所有者的商标。安装器基于 ma1co 的
[PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)（MIT）。*
