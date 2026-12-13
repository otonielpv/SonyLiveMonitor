# Live Monitor 应用 —— 整备版

[English](live-monitor-app.md) · [Español](live-monitor-app_es.md)

本分支（`feature/live-monitor-app`）是 Android/iOS `SonyLiveMonitor` 应用加上相机端 SmartRemote 补丁的**唯一整合主线**，取代此前的各特性分支。

## 包含内容

1. **STA 适配 + avContent** —— 应用可在相机接入现有 Wi-Fi（STA）时正常工作，无需强制走 Wi-Fi Direct（P2P）。`CameraHostRewriter` 从当前连接的网络解析出真实相机地址，`SonyCamera` 同时暴露 `camera` 与 `avContent` 端点（`http://192.168.122.1:8080/sony/avContent`，会改写为真实主机）。相机补丁 `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` 以 avContent 版本为基（encodeAtPlay 开启、去除 movie 机型黑名单、`mod.sony` 包名、启用 `/sony/avContent`），并加入应用内 STA/P2P 网络模式对话框。
2. **音量键快门** —— 音量加/减与屏幕快门等效。默认常开，详见 [volume-shutter_zh.md](volume-shutter_zh.md)。
3. **相机式界面** —— 顶部图标行、含 Camera/View/App 三个 tab 的设置面板、底部相机 dock（相册/环形快门/旋转）、W/T 变焦条。图标取自 Font Awesome Free 与用户提供的 iconfont SVG，无手绘。

## 本次构建的界面修复与 HUD

- 设置面板改为覆盖预览，不再把预览顶下来。
- 横屏旋转改用 `(rotation - deviceRotation)`，左右横屏都与屏幕图标一致（消除 180° 颠倒）。
- HUD 阴影改用 `setShadowLayer`（消除发虚描边与 wifi 行字号不匹配）。
- 滚动值条：隐藏滚动条、少量项居中、紧贴顶栏下方。
- 相机枚举值经 `Strings.tv()` 翻译（闪光/对焦/连拍/白平衡/拍摄模式），chip 标签保留翻译后的标题。
- 新增 HUD 曝光行——**ISO、快门、EV ±0.0、F**——白色加粗半透明，居中显示在 W/T 按钮上方。

## 构建与测试

```bash
cd android
JAVA_HOME=D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8 \
  ./gradlew assembleDebug testDebugUnitTest
```

Debug 包：`android/app/build/outputs/apk/debug/app-debug.apk`。相机补丁重建：`python camera-patches/build_ap_modes.py`（见 `docs/camera-patches/apmodes-test-matrix.md`）。

## 相机补丁状态

相机补丁 `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` 已**真机验证可用**（STA 与 P2P 两种模式）。STA 要求**先**在相机自带的 Wi-Fi 设置里接入路由器，再启动补丁版应用；否则选择 STA 会一直停在连接画面。各版本演进与真机结论见 [`../camera-patches/apmodes-test-matrix.md`](../camera-patches/apmodes-test-matrix.md)，诊断埋点说明见 [`../camera-patches/slog-diagnostic-notes.md`](../camera-patches/slog-diagnostic-notes.md)。

## 已知限制

- 上方截图中的 HUD 曝光行、旋转修复、面板覆盖尚未真机验证。
