> English version: [`volume-shutter.md`](volume-shutter.md) · Versión en español: [`volume-shutter_es.md`](volume-shutter_es.md)

# 音量键快门（Android）

## 功能说明

- Android 端音量键快门**默认常开**。原 `App` 分组中的 `Vol key` 开关已移除：W/T 变焦是屏幕按钮，硬件音量键在应用内没有其他用途。
- 在实时取景界面按下 **音量加（Volume Up）** 或 **音量减（Volume Down）**，都会执行与屏幕快门按钮相同的拍摄流程。
- 旧版本保存过的 `volume_shutter` 偏好会被忽略（`onCreate` 中强制 `volumeShutterEnabled = true`），从旧版升级不会出现快门被关掉的情况。

## 实际复用的快门调用路径

本次实现没有复制拍照逻辑，只复用了现有屏幕快门路径：

1. `MainActivity.buildShutterButton()` 中屏幕快门按钮点击回调：`setOnClickListener { takePicture() }`（`MainActivity.kt`）。
2. `MainActivity.dispatchKeyEvent()` 在满足拦截条件时调用同一个 `takePicture()`（`MainActivity.kt`）。
3. `MainActivity.takePicture()`（`MainActivity.kt`）：
   - 若 `shootMode == "movie"`：通过 `SonyCamera.call(SonyCamera.cameraEndpoint, "startMovieRec"/"stopMovieRec")` 开始/停止录像，并更新按钮显示。
   - 若为照片模式：设置 `capturing`、记录应用触发拍摄时间、调用 `GeotagManager.recordCapture(applicationContext)`，然后在 `apiExecutor` 中调用 `SonyCamera.call(SonyCamera.cameraEndpoint, "actTakePicture")`；失败时清理待处理标记并 toast 错误。

也就是说，音量键与屏幕快门共用同一套“自动对焦/拍照/录像切换”分支逻辑（以 `takePicture()` 当前实现为准）。

## 按键处理与防重复

- 仅处理 `KEYCODE_VOLUME_UP` / `KEYCODE_VOLUME_DOWN`。
- 仅在 `ACTION_DOWN` 的首次非重复事件触发一次 `takePicture()`：
  - `event.repeatCount > 0` 的重复事件不触发。
  - 同一按键未抬起前的重复 down 不触发（按键状态去重）。
- `ACTION_UP` 清理该按键状态；界面 `onStart/onStop` 也会清理状态，避免生命周期边界残留。
- 长按音量键不会因系统重复事件导致连续重复拍照（以按键事件去重逻辑为准；未做真机长按验证）。

## 拦截条件（避免误伤）

只有同时满足以下条件才拦截音量键：

- 设置开关已开启（现在恒为开启）；
- `MainActivity` 处于活动实时取景状态（`active && !openingGallery && !isFinishing`）；
- 当前焦点不是文本输入框（`currentFocus !is EditText`）；
- 当前没有受跟踪的模态对话框显示（连接对话框/诊断对话框通过 `showTrackedDialog()` 跟踪）。

不满足条件时，事件交回系统默认处理：

- 输入框/对话框场景：不抢占音量键。
- 返回键及其他按键：不拦截。

## 设置持久化

- 运行时开关在 `MainActivity.onCreate()` 中强制为 `true`；旧偏好键 `volume_shutter`（`VolumeShutterSettings.PREF_KEY`）仅为 `enabledOrDefault()` 兼容保留，UI 不再读写。

## iOS 评估结论（Android-only）

已检查 iOS 工程（`ios/SonyLiveMonitor/*.swift`）：

- 未发现现有硬件音量键拦截能力（无 `MPVolumeView`、`AVAudioSession` 输出音量监听、`AVSystemController` 等相关实现）。
- 项目当前仅使用 `UserDefaults` 持久化少量 UI/地理位置设置，无音量键快门链路。

结论：**iOS 不实现音量键快门（Android-only）**。

原因：iOS 公共 API 不提供可靠、可审核的硬件音量键按下事件拦截方案；常见“监听系统音量变化”方式存在系统音量被改动、副作用明显、行为随系统版本变化等问题，不符合本需求“可靠拦截/不破坏系统行为”的要求。本次未引入私有 API，也未伪造 iOS 支持。

## 修改文件

- `android/app/src/main/java/com/otoniel/sonylivemonitor/MainActivity.kt`
  - 强制开启设置、`dispatchKeyEvent()` 拦截、对话框跟踪；删除 `Vol key` 开关。
- `android/app/src/main/java/com/otoniel/sonylivemonitor/VolumeShutterController.kt`
  - 设置默认值（`true`）/Key 常量与纯 Kotlin 按键映射、拦截条件、重复事件抑制逻辑。
- `android/app/src/test/java/com/otoniel/sonylivemonitor/VolumeShutterControllerTest.kt`
  - 新增 JVM 单元测试。
- `docs/app/volume-shutter.md` / `docs/app/volume-shutter_es.md` / `docs/app/volume-shutter_zh.md`
  - 本说明文档。

## 测试与结果

### 已执行

- 代码静态检查：
  - `git -C D:\Project\SonyCamera\SonyLiveMonitor-git diff --check`（通过，无输出）。

### 已执行验证

- 命令：
  - `cd D:\Project\SonyCamera\SonyLiveMonitor-git\android && ./gradlew :app:testDebugUnitTest --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" --console=plain`
- 结果：`BUILD SUCCESSFUL`；`compileDebugKotlin`、`compileDebugUnitTestKotlin`、`testDebugUnitTest` 均通过。

### 新增单元测试覆盖点（已执行）

- 开关默认值为开启；未配置时使用默认值；已保存值覆盖默认值。
- Volume Up / Volume Down 映射为可触发键；其他按键（如 Back/Enter）不映射。
- 拦截条件：仅“开关开启 + 实时取景活跃 + 无文本输入焦点 + 无模态对话框”时允许拦截。
- 重复事件抑制：`repeatCount > 0` 不触发；同一按键按住不重复触发；抬起后可再次触发；`clear()` 可重置状态。

## 未验证项（需要真机/Android 构建环境）

- 未在真实 Android 设备上验证音量键物理按下/长按行为（不同厂商 ROM 的按键事件序列可能有差异）。
- 未在真实设备上验证“开关关闭时系统音量变化”与“开关开启时拍照”体验。
- 未在真实相机连接状态下验证音量键触发后的对焦/拍照/录像行为与 toast 提示。
- 未做真机按键事件验证；Gradle JVM 单元测试已通过。

## 风险与说明

- 本实现按“按下事件（ACTION_DOWN）首次非重复事件”触发，避免长按重复；这与屏幕点击触发语义一致，但不改变 `takePicture()` 内部的相机端行为（相机端对焦/拍照时序由相机 API 决定）。
- 为避免影响输入体验，仅对无文本焦点且无模态对话框的实时取景状态拦截音量键；其他页面/状态不做全局拦截。
- 本次音量键功能未修改 `camera-patches/`、固件、iOS 代码，也未提交 git。
