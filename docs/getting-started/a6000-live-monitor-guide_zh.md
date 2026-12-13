# Sony a6000 —— 无线实时监视、相机存储卡相册与 RAW 下载

English version: [a6000-live-monitor-guide.md](a6000-live-monitor-guide.md) · [Español](a6000-live-monitor-guide_es.md)

**把 Sony a6000 变成一台像样的无线监视器**：录制视频时实时预览持续运行，还可以在应用内访问相机的 SD 卡，浏览照片并把 JPEG 或 **RAW/ARW** 直接传到手机上。

本文取代我此前“录制时保持实时预览不中断”的临时办法。那个技巧只是重新启用了机身的 **MOVIE** 按钮。而这是一套真正的应用：**SonyLiveMonitor**（Android + iOS）与相机上经过打补丁的 Smart Remote Control 通信。

> ⚠️ **这不是索尼官方的方法。** 你需要用逆向工程工具（PMCA‑RE / OpenMemories）替换相机内的应用。**请先备份原有的 Smart Remote Control APK。** 风险自负。

---

## 你将获得

- **手机上的无线实时监视器**（低延迟；在真实 a6000 上实测约 25 fps）。
- **录制视频时实时预览保持开启** —— 在相机上按 MOVIE（或从应用里开始录制），同时继续在手机上监视。
- **屏幕工具**：曝光表（直方图 + EV + 过曝/欠曝裁剪提示）、构图网格、触摸对焦、镜像预览、ISO / 快门 / 光圈 / EV / 白平衡 / 驱动模式控制，以及电动变焦。控制项按 Camera、View 和 App 三个标签页分组。
- **相机存储卡相册**（新增部分）：浏览 SD 卡上的所有内容 —— 包括用物理快门拍摄的照片 —— 并支持全屏查看。
- **下载 JPEG 或 RAW/ARW** 到手机。支持多选、进度对话框和可选的目标文件夹。下载始终是明确的主动操作。

整套方案涉及两个部分：

| 部分 | 运行位置 | 说明 |
|---|---|---|
| **打过补丁的 Smart Remote Control** | 相机上 | 启用了 `avContent` 的 Smart Remote，因此存储卡相册 / RAW API 可用 |
| **SonyLiveMonitor** | 手机上 | 通过相机 Wi‑Fi 连接的原生 Android 应用 / SwiftUI iOS 应用 |

---

## 所需条件

- 装有 **Smart Remote Control / Mando a dist. inteligente** 的 Sony a6000（ILCE‑6000）。
- 一台电脑（Windows / macOS / Linux）和一根 **USB 数据线**（不能是仅充电线）。
- **PMCA‑RE** —— 用于向兼容的索尼相机安装应用。
- **OpenMemories: Tweak** —— 用于启用 ADB，以便备份原始 APK。
- **Android Platform Tools / ADB**。
- Releases 页面上的两个 APK（链接见下）。

### 下载

- **SonyLiveMonitor（手机应用，Android）：** `SonyLiveMonitor-vX.Y.apk`
  → https://github.com/otonielpv/SonyLiveMonitor/releases/latest
- **打过补丁的 Smart Remote（相机应用）：** `SonyLiveMonitor-a6000-avcontent.apk`
  → https://github.com/otonielpv/SonyLiveMonitor/releases/latest
- **iOS：** 在 Xcode 中从源码构建，或者用 AltStore 侧载 Releases 页面上的未签名 IPA。参见仓库 README。

### 参考链接

- PMCA‑RE：https://github.com/ma1co/Sony-PMCA-RE
- OpenMemories: Tweak：https://github.com/ma1co/OpenMemories-Tweak
- Android Platform Tools：https://developer.android.com/tools/releases/platform-tools

---

## A 部分 —— 给相机打补丁

> ### 🚀 有更简单的办法
>
> 用**一键安装器**可以跳过 A 部分的全部步骤：连接相机，按一个按钮，完成。无需命令行，无需配置 PMCA‑RE，而且可以用 **Restore original**（恢复原版）自行撤销。
>
> 👉 **[快速安装指南](installer-guide.md)**
>
> 下面的手动步骤依然有效，出错时可作为参考。

### 1. 安装 PMCA‑RE

从 https://github.com/ma1co/Sony-PMCA-RE/releases 下载并解压，例如解压到 `C:\sony-a6000\pmca`。在 Windows 上会得到可直接运行的 `pmca-gui-v0.18-win.exe` 和 `pmca-console-v0.18-win.exe` 等程序。

在 macOS/Linux 上从源码运行：

```
git clone https://github.com/ma1co/Sony-PMCA-RE.git
cd Sony-PMCA-RE
python3 -m pip install -r requirements.txt
python3 pmca-console.py info
```

### 2. 相机 USB 设置

在相机上设置 **MENU → Setup → USB Connection → Mass Storage**，然后用真正的 USB 数据线连接。关闭所有可能占用相机的索尼 / 照片 / 云同步软件（Imaging Edge、PlayMemories、照片、Dropbox、Google Drive）。保持电池有电，并插入 SD 卡。如果无法识别相机，拔线、关机再开机，然后重新连接。

### 3. 安装 OpenMemories: Tweak

在 `pmca-gui` 中：**Get camera info** → 确认是 `ILCE-6000` → **Install app** 标签页 → 选择 **OpenMemories: Tweak** → **Install selected app**。安装期间不要断开连接。也可以使用控制台：

```
pmca-console-v0.18-win.exe install -i      # Windows，然后选择 OpenMemories: Tweak
python3 pmca-console.py install -i         # macOS/Linux，从源码运行
```

### 4. 启用 ADB 并备份原始应用

在相机上：**Applications → OpenMemories: Tweak → Developer**，启用 **Enable Wi‑Fi** 和 **Enable ADB**。记下相机 IP。同时设置 **MENU → Setup → Power Save Start Time → 30 min**，避免过程中自动休眠。

```
adb connect CAMERA_IP:5555
adb devices                                    # 预期结果：192.168.x.x:5555 device
adb shell pm path com.sony.imaging.app.srctrl  # 例如 /data/app/com.sony.imaging.app.srctrl-1.apk
adb pull /data/app/com.sony.imaging.app.srctrl-1.apk "C:\sony-a6000-backup\SmartRemote_original_a6000.apk"
```

**确认备份文件存在且不为 0 KB，并把副本存放在安全的地方。** 一旦出错，你就是靠它恢复原厂应用。

### 5. 安装打过补丁的 Smart Remote

从 Releases 页面下载 `SonyLiveMonitor-a6000-avcontent.apk`。安装前先断开 ADB，并切回 USB Mass Storage：

```
adb disconnect
adb kill-server
```

然后用 PMCA‑RE 安装：

```
pmca-console-v0.18-win.exe install -f "C:\sony-a6000\SonyLiveMonitor-a6000-avcontent.apk"     # Windows
python3 pmca-console.py install -f /path/to/SonyLiveMonitor-a6000-avcontent.apk               # macOS/Linux
```

如果 PMCA‑RE 因为 Smart Remote 已安装而拒绝执行（**仅在完成备份后这样做**）：在相机上进入 **Applications → Application Management**，卸载 **Smart Remote Control**，然后重新运行安装。完成后重启相机 —— Applications 列表中应出现 **SonyLiveMonitor** 图标。

---

## B 部分 —— 连接手机

### Android

1. 在相机上打开 **Applications → SonyLiveMonitor**（打过补丁的 Smart Remote）。它会创建一个 `DIRECT-xxxx:ILCE-6000` Wi‑Fi 热点。
2. 在手机上安装 `SonyLiveMonitor-vX.Y.apk`。
3. 打开应用，点按 **Connect** —— 它会加入相机 Wi‑Fi 并开始实时预览。之后会自动重连。

### iOS

iOS 无法通过代码加入 Wi‑Fi 网络，因此需要一次性手动操作：先打开相机应用，然后在 iPhone 上进入 **Settings → Wi‑Fi**，使用相机上显示的密码加入 `DIRECT-xxxx:ILCE-6000` 网络。返回 SonyLiveMonitor。首次使用时请允许 **Local Network**（本地网络）权限，否则无法访问相机。

---

## 使用方式

- **边监视边录制：** 相机录制时实时预览保持显示。可以用屏幕快门（视频模式下）或物理 MOVIE 按钮开始 / 停止录制。
- **镜像预览 / 自拍模式：** 打开 **View** 标签页并启用 **Mirror**，自拍时左右移动就会像照镜子一样。此设置只影响手机预览，相机录制的画面永不翻转。镜像预览开启时，触摸对焦会自动校正。
- **控制标签页：** 相机曝光与拍摄控制在 **Camera** 下，监视辅助工具在 **View** 下，连接、相册和诊断信息在 **App** 下。应用会记住上次选择的标签页。
- **相机存储卡相册：** 点按 **Camera card**。缩略图分页加载；点按可进入全屏查看，双指缩放，并**左右滑动**切换照片。
- **下载 JPEG / RAW：** 选择一张或多张照片，点按 **Download**，然后选择 JPEG、RAW 或 JPEG+RAW。居中的进度对话框会阻挡操作，直到下载完成。
- **为 JPEG 和 RAW 写入地理位置：** 拍照前先打开 **Location: ON**。使用 SonyLiveMonitor 期间，手机会在本地保留 24 小时的位置记录。连接状态下，应用会监听相机的 `StillCapturing` 事件，并在物理快门和应用内快门触发时冻结手机的最新位置。下载时，每个 JPEG 和 ARW 都会按其拍摄时间匹配并写入 GPS 元数据，不改变图像分辨率，也不重新压缩。相机存储卡上的副本永远不会被修改。如果五分钟内没有位置记录，文件将原样保存，应用会显示警告。
- **从相机存储卡删除：** 选择一张或多张照片，点按 **Delete**。Android 和 iOS 都要求二次确认，因为该操作无法撤销。只有当相机报告 API 支持时，该按钮才会出现。
  - 如果选择 **RAW**，而部分所选照片没有 RAW 文件，这些照片会被跳过 —— 有 RAW 的那些仍会下载。只有当所选照片**全部**没有 RAW 时才会出现警告。
  - **Android** 保存到 `Download/SonyLiveMonitor`（或你选择的文件夹）。**iOS** 保存到 **文件**应用中的 *Sony Live Monitor*（或你选择的文件夹）。

---

## 恢复原始应用

**简单办法：** 打开一键安装器，连接相机后按 **Restaurar original**（恢复原版）。它内置索尼原厂 Smart Remote Control v4.30，因此可离线使用，不需要你自己的备份。

由于打过补丁的应用使用不同的包名（`mod.sony.imaging.app.srctrl` 对比 `com.sony.imaging.app.srctrl`），两个应用可以共存 —— 恢复时无需先卸载任何东西。

**手动方式**：重新安装你从自己相机里取出的备份：

```
pmca-console-v0.18-win.exe install -f "C:\sony-a6000-backup\SmartRemote_original_a6000.apk"   # Windows
python3 pmca-console.py install -f /path/to/SmartRemote_original_a6000.apk                     # macOS/Linux
```

如果 PMCA‑RE 无法覆盖打过补丁的应用，先在相机的 **Applications → Application Management** 中卸载它，再安装备份。

---

## 故障排查

**`adb devices` 为空** —— 执行 `adb kill-server && adb start-server && adb connect CAMERA_IP:5555`。确认 OpenMemories 中的 **Enable ADB** 已开启、相机没有休眠，且防火墙没有拦截 ADB。

**PMCA‑RE 检测不到相机** —— 使用真正的 USB *数据* 线，换一个接口，把 USB Connection 设为 Mass Storage，并关闭任何可能占用相机的应用。

**相机上安装失败（`Communication error`）** —— 相机的旧版 Android 只接受 **v1 / SHA1** 签名的 APK。Releases 页面上的 APK 已经按此方式签名；如果你自行重新构建，请用 `apksigner` 加上 `--v1-signing-enabled true --v2-signing-enabled false` 签名。

**应用没有图标 / 图标错误** —— 重新安装当前 Releases 的 APK；旧版本的图标放在了错误的资源目录，与相机 4:3 屏幕不匹配。

**完全无法使用 / 想恢复原厂应用** —— 恢复你自己的原始 APK 备份（见上文）。备份就是为这种情况准备的。

---

*SonyLiveMonitor 是一个独立项目，与索尼无关联，也未获得索尼认可。“Sony”和“a6000”是其各自所有者的商标。*
