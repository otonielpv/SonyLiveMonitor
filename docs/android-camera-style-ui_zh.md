# Android 相机风格界面分支

[English](android-camera-style-ui_en.md) · [Español](android-camera-style-ui_es.md)

本分支只改动 Android `SonyLiveMonitor` 应用的界面呈现。它基于干净的上游 `main` 提交（`7444e93`），可作为独立 PR 提交。相机 API 调用、拍摄、连接和实时预览逻辑均未改动。

## 视觉参考

用户提供三张手机相机参考图，副本位于 `docs/design-references/`：

- `vivo-camera-ui-reference.png`：顶部图标行、3x3 网格、对焦框、焦段条、模式行、居中环形快门、左下角相册入口。
- `oppo-camera-ui-reference.png`：顶部功能图标、变焦选择器、模式条、橙色快门、左侧相册、右侧翻转。
- `iphone-camera-ui-reference.png`：极简顶部状态行、变焦条、模式条、居中环形快门、左侧相册、右侧翻转。

借鉴的是相机式**底部 dock**：左侧相册、中央大快门、右侧次要控制、上方紧凑模式条。图片仅作参考，应用内不包含第三方素材。

## 图标来源

没有手绘图标。图标来自 Font Awesome Free 6，以及用户提供的两个 iconfont SVG：

- 字体：`android/app/src/main/assets/fonts/fa-solid-900.ttf`
- 许可证：`android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt`（CC BY 4.0，https://fontawesome.com/license/free）
- 字体 SHA-256：`af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- 许可 SHA-256：`9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

`FontAwesomeIcons.kt` 只加载一次字体，可绘制到 Canvas，也可作为带色调的 Drawable 使用。光圈和快门速度图标来自 `docs/icons/`，转换为 `res/drawable/ic_camera_aperture.xml` 和 `ic_camera_shutter.xml`，没有编造任何路径数据。

## 最终行为

- 只有齿轮打开设置面板；其余顶部按钮只打开各自的数值条。面板默认关闭，并且在物理位置上从顶栏下方开始，不会遮住顶栏。
- 顶栏包含 ISO（粗体文字）、光圈与快门（矢量图标）、闪光灯和齿轮，均为 34dp 按钮。顶栏自身绘制不透明、无变换的黑色背景，五个图标随设备物理方向旋转（见下方平台约束）。
- Camera/View/App 标签和 Photo/Video 模式采用图标与文字同排显示。图标以同一 paint 实测的文字墨迹盒为中心，因此不需要按字体或字号手调偏移量。
- 面板按钮统一 12sp 单行、48dp 高；网格按行自适应，底部预留 28dp，避免最后一行被圆角裁掉。带图标的按钮（HDMI、Link、Gallery、GPS、Diag）文字左对齐、图标右对齐，左右内边距一致。
- HUD 锚定在预览左上角，打开面板时不会移动；预览本身从顶栏/已打开面板下方开始。
- WiFi 与 HDMI/UVC 的等待提示共用同一锚点：有预览帧时以适配后的预览矩形为准，否则以整个 Surface 为准。WiFi 提示文案为 `(Link button in the settings panel)`。
- 底部 dock 包含 Photo/Video 模式条、左侧相册、中央 84dp 快门、右侧视角旋转。W/T 仍是 dock 上方的小型半透明胶囊。
- Activity 锁定竖屏。只有实时预览画布和图标按钮随设备旋转，布局不切换到横屏 XML。
- 界面提供英文、西班牙文和中文。系统语言为 `es` 或 `zh` 时自动切换，其余情况回退英文；面板按钮文案刻意保持简短，避免窄格溢出。桌面应用名同样本地化：中文为“刀法遥控”，其余语言为 "Sony Live Monitor"。

## 平台约束：SurfaceView 上方的旋转视图

SurfaceView 通过在窗口上挖出透明区域来显示自身画面。该区域按**布局位置**计算；使用布局后变换（`View.rotation`、平移、缩放）绘制的同级视图，可能无法正确与 Surface 合成。顶栏图标旋转时，其父容器透明，导致该区域仍被挖空：图标看不见但仍可点击，横屏冷启动时也会出现。

修复保留了需求中的旋转：顶栏自身在其布局位置绘制不透明黑底，图标在这一区域内旋转。预览永远不会画进这条区域，因此视觉上无变化。不要移除该背景，也不要在未准备不透明、无变换底板的情况下，在 SurfaceView 上方添加带变换的视图。

## 文件

- `FontAwesomeIcons.kt`：字体加载、Canvas 绘制、带色调 Drawable。
- `CameraShutterButton.kt`：琥珀色外环、拍照白色圆盘、录像红色圆盘；保留原有 `takePicture()` 路径。
- `MainActivity.kt`：命令式界面（无 XML 布局）、顶栏、面板、dock、HUD 锚定、设备旋转处理。
- `res/drawable/ic_camera_aperture.xml`、`ic_camera_shutter.xml`：用户提供的 SVG 图标。
- `docs/`：本文件及 `_en`、`_es` 版本、设计参考和图标来源。

## 验证

使用本地便携工具链执行：

```bash
export JAVA_HOME="D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8"
export PATH="$JAVA_HOME/bin:$PATH"
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  -PversionCode=2525 -PversionName=0.25-ui-20261212-25 \
  :app:compileDebugKotlin :app:assembleDebug --console=plain
```

- `compileDebugKotlin` 与 `assembleDebug`：成功。
- 交付真机测试的产物：`artifacts/SonyLiveMonitor-0.25-ui-20261212-25-debug.apk`，SHA-256 `8aefb31128da297622669861960762ef1da70aebb345550e1b7a292719e6d92d`。
- 该包使用 debug 证书签名；安装前需先卸载上游 release 版本。
- 开发环境没有模拟器，也没有 adb 设备。竖屏布局、设备旋转、横屏冷启动、面板开关已在需求方的手机上验证。本分支不包含界面自动化测试。
