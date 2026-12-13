# Sony a6000 —— 无线实时监视器：快速安装

English version: [installer-guide.md](installer-guide.md) · [Español](installer-guide_es.md)

**几分钟即可把 Sony a6000 变成无线监视器。** 连接相机，按一下按钮，搞定。无需命令行、无需 Python、无需 PMCA-RE 设置。

这是最简单的路径。如果你更想逐步手动操作——或者这里某个环节失败了——请参阅[手动指南](a6000-live-monitor-guide.md)。

> ⚠️ **并非索尼官方方法。** 它会使用逆向工程工具替换相机内的应用。该操作是可逆的：安装器内置索尼原版应用，一键即可还原。请自行承担风险。

---

## 你需要准备

- 一台**索尼 a6000**（ILCE-6000），且已安装 *Smart Remote Control（智能遥控）*。
- 一台运行 **Windows、macOS 或 Linux** 的电脑。
- 一根 **USB 数据线**——很多廉价线缆只能充电，无法使用。
- 一部用于监视器应用的 **Android 手机或 iPhone**。

你**不**需要 Python、PMCA-RE、ADB 或 OpenMemories: Tweak。安装器已内置所需的一切。

---

## 第 1 步 —— 下载安装器

从 [Releases 页面](https://github.com/otonielpv/SonyLiveMonitor/releases/latest)下载：

| 系统 | 文件 |
|---|---|
| Windows | `SonyLiveMonitor-Installer-vX.Y-windows.exe` |
| macOS | `SonyLiveMonitor-Installer-vX.Y-macos.dmg` |
| Linux | `SonyLiveMonitor-Installer-vX.Y-linux` |

文件名中的 `vX.Y` 是**安装器所安装的相机应用版本**，因此始终与同一 Release 中一起发布的手机应用版本一致。

顺便在同一页面下载手机应用：

- **Android：** `SonyLiveMonitor-vX.Y.apk`
- **iOS：** 在 Xcode 中从源码构建，或用 AltStore 侧载未签名的 IPA。

> **注意区分两个 APK。** `SonyLiveMonitor-vX.Y.apk` 装到你的**手机**上。名称中带 `avcontent` 的那个是给**相机**用的，安装器会自动处理——你永远不需要手动安装它。

### 首次运行注意事项

- **Windows：** SmartScreen 可能提示该应用无法识别——因为二进制文件未做代码签名。选择 *More info → Run anyway（更多信息 → 仍要运行）*。
- **macOS：** 首次运行时右键点击应用 → **Open（打开）**（它未使用 Apple 开发者账号签名）。
- **Linux：** 先赋予可执行权限，访问 USB 时可能需要 `sudo`：

  ```
  chmod +x SonyLiveMonitor-Installer-*-linux
  ./SonyLiveMonitor-Installer-*-linux
  ```

---

## 第 2 步 —— 连接相机

1. 将相机**开机**，确保电池有电且已插入 SD 卡。
2. 设置 **MENU → Setup → USB Connection → Mass Storage（大容量存储）**。
3. 用 USB **数据**线连接相机。
4. 关闭任何可能占用相机的程序：Imaging Edge、PlayMemories、Photos、Dropbox、Google Drive。

还建议设置：**MENU → Setup → Power Save Start Time → 30 min**，以免相机在安装过程中休眠。

---

## 第 3 步 —— 安装

打开安装器。它会自动查找相机，找到后会显示型号。

```
┌──────────────────────────────────────────┐
│  Sony Live Monitor                       │
│  Install the patched Smart Remote…       │
│                                          │
│  ● Camera detected: ILCE-6000            │
│    Ready to install.       [Search again]│
│                                          │
│  ▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░                   │
│                                          │
│  [ Install on camera ]  [Restore original]│
└──────────────────────────────────────────┘
```

按 **Install on camera（在相机上安装）** 并确认。安装过程中相机会自行断开并重新连接——这是正常现象，请勿拔下数据线。

完成后：**重启相机**，然后打开 **Applications → SonyLiveMonitor（应用 → SonyLiveMonitor）**。

---

## 第 4 步 —— 连接手机

相机应用会创建一个名为 `DIRECT-xxxx:ILCE-6000` 的 Wi-Fi 热点。

**Android** —— 安装 `SonyLiveMonitor-vX.Y.apk`，打开后点击 **Connect（连接）**。它会加入相机的 Wi-Fi 并开始实时取景，之后也会自行重连。

**iOS** —— iOS 无法通过程序加入网络，因此需要手动加入一次：**Settings → Wi-Fi → `DIRECT-xxxx:ILCE-6000`**，密码显示在相机上。然后返回应用，首次询问时允许 **Local Network（本地网络）** 权限，否则无法访问相机。

就这样——现在手机上已经有实时取景了，而且相机录制视频时它会持续运行。

---

## 更新到新版本

新版本发布后，下载新的安装器，像之前一样运行即可。按钮会显示为 **Update / reinstall（更新 / 重新安装）**，因为安装器会检测到相机上已装有该应用。

覆盖安装是常用的更新方式——新版本会直接替换旧版本。你的照片、相机设置和手机应用都不会受到影响。无需先卸载任何东西，也无需在中间还原原版应用。

记得也更新**手机应用**（同一 Release 中的 `SonyLiveMonitor-vX.Y.apk`），因为两者需要配合使用。

> **务必使用与手机应用同一 Release 的安装器。** 每个安装器都内置了自己的那份相机应用，因此较旧的安装器会安装较旧的应用。只有下载最新的安装器，才会得到最新的应用。
>
> 无论你用的是哪个 Release，相机报告的该应用版本都是 `4.30`——因为补丁版应用从索尼那里继承了这个版本号。因此安装器无法判断相机上的副本比它内置的副本更旧还是更新。拿不准时直接安装即可：这是无害的。

---

## 还原

点击 **Restore original（还原原始版本）**。安装器内置索尼原版 *Smart Remote Control*（v4.30），因此该操作可离线完成，也无需你自行备份。

补丁版应用使用不同的包名（`mod.sony.imaging.app.srctrl`，而非 `com.sony.imaging.app.srctrl`），因此**两个应用可在相机上共存**。还原不会卸载任何东西——你只需在 *Applications（应用）* 菜单中选择打开哪一个。

### 备份你自己的应用副本（可选）

**Back up via ADB（通过 ADB 备份）** 复选框会把*你的*相机上的 APK 保存到磁盘。它已不再是必需的，但如果你的相机运行的版本不是 4.30，且你想精确保留它，这个选项仍然有用。

该功能需要在相机上启用 ADB，这是一个手动步骤：安装 *OpenMemories: Tweak*，然后进入 **Applications → OpenMemories: Tweak → Developer → Enable Wi-Fi + Enable ADB（应用 → OpenMemories: Tweak → 开发者 → 启用 Wi-Fi + 启用 ADB）**，并将电脑连接到相机的 Wi-Fi。之后安装器会自行找到相机并拉取 APK。

---

## 如果出了问题

在安装器中打开 **▸ Show details（显示详情）**——完整日志就在那里，这也是你首先应查看的地方。

**“No camera detected（未检测到相机）”** —— 这是最常见的问题，几乎总是线缆或 USB 模式导致的。请确认 **USB Connection（USB 连接）** 确实设置为 *Mass Storage（大容量存储）*，换一个 USB 端口试试，如果有其他线缆也换一根试试：只能充电的线缆非常常见，而且外观一模一样。如果仍然检测不到，就拔下线缆，将相机关机再开机，然后重新连接。

**找到了相机但安装失败** —— 关闭 Imaging Edge / PlayMemories 以及任何照片或云盘应用，然后拔下相机再重新连接。电脑上可能有其他程序占用了该设备。

**“The camera did not reconnect in time（相机未及时重新连接）”** —— 相机在过程中会重启进入安装模式，偶尔会比较慢。拔下线缆，重新插上，然后再次点击 **Install on camera（在相机上安装）**。

**“No USB driver available (libusb not found)（没有可用的 USB 驱动，找不到 libusb）”** —— 这只会出现在 Linux（`sudo apt install libusb-1.0-0`）或 macOS（`brew install libusb`）上。在 Windows 上，以 *Mass Storage（大容量存储）* 模式连接即可完全避免此问题。

**相机应用图标不对，或完全无法工作** —— 点击 **Restore original（还原原始版本）**，然后重新安装一次。

---

## 进阶：命令行

同一个可执行文件支持无界面运行，便于编写脚本或调试：

| 选项 | 作用 |
|---|---|
| `--console` | 使用文本模式而非窗口界面 |
| `--restore` | 重新安装索尼原版 Smart Remote |
| `-y` | 跳过确认提示 |
| `--selftest` | 检查内置的 APK 与 PMCA-RE 是否齐全 |

---

*SonyLiveMonitor 是一个独立项目，与索尼无隶属关系，也未获索尼认可。“Sony”和“a6000”是其各自所有者的商标。本安装器基于 ma1co 的 [PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)（MIT 许可证）构建，与相机通信的实际工作由 PMCA-RE 完成。*
