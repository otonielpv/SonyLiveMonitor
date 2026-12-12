# Android camera-style UI branch

This branch changes only the Android `SonyLiveMonitor` app presentation. It is based on the clean upstream `main` commit (`7444e93`) so it can be proposed as an independent pull request.

## Visual references

The user supplied three phone-camera references to keep the layout grounded. Copies are stored under `docs/design-references/`:

- `vivo-camera-ui-reference.png`: top icon row, 3x3 grid, focus box, focal-length strip, `拍照 / 录像 / 专业 / 抓拍` mode row, centered ring shutter, gallery entry at bottom left.
- `oppo-camera-ui-reference.png`: top function icons, zoom selector, `夜景 / 视频 / 照片 / 人像 / 更多` mode strip, orange shutter, gallery entry left, flip control right.
- `iphone-camera-ui-reference.png`: minimal top status row, grid, `.5 / 1x / 2` zoom strip, `摄影 / 慢动作 / 视频 / 照片 / 人像 / 全景` mode strip, centered ring shutter, gallery thumbnail left, flip control right.

The borrowed pattern is the camera-style **bottom dock**: gallery on the left, large centered shutter, secondary control on the right, and a compact mode strip above it. These images are visual references only; no third-party artwork or brand asset is used in the app.

## Icon source

No icons are hand-drawn. Icons come from Font Awesome Free 6:

- Font: `android/app/src/main/assets/fonts/fa-solid-900.ttf`
- License: `android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt`
- License page: https://fontawesome.com/license/free
- Font SHA-256: `af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- License SHA-256: `9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

Glyphs used by `FontAwesomeIcons.kt`: camera (`f030`), video (`f03d`), images (`f302`), image (`f03e`), gear (`f013`), Wi-Fi (`f1eb`), play (`f04b`), pause (`f04c`), sliders (`f1de`), chevrons (`f053`/`f054`), arrows-rotate (`f021`), and expand (`f065`). The glyph codepoints were checked against the bundled font's cmap.

## What changed

- `FontAwesomeIcons.kt` loads the bundled font once and provides:
  - `draw(...)` for Canvas rendering.
  - `drawable(...)` for compound drawables on existing `Button` controls, with tint support so selected/unselected states keep icons readable.
- `CameraShutterButton.kt` is a camera-style shutter control:
  - White outer ring over a dark translucent body.
  - Plain white inner disc in photo mode, with no glyph or camera icon.
  - Red inner disc in movie mode; no icon is drawn inside the shutter.
  - It is fixed in the bottom dock and keeps the existing `takePicture()` click path.
- `MainActivity.kt` presentation changes:
  - A new bottom camera dock with `Photo` / `Video` mode strip, gallery button at left, centered shutter, view-rotation button at right, and a gear button at the mode strip's right edge to show/hide the control panel.
  - The control panel is visible by default; the gear entry keeps it reachable if the user hides it.
  - The control panel is moved above the dock and uses a near-black rounded surface, thin white borders, and an amber selected accent.
  - Camera/View/App tabs show Font Awesome camera, sliders, and gear icons.
  - Gallery, Connect, Video source, Diag, and zoom controls use Font Awesome glyphs.
  - The shutter is no longer a Unicode `●`/`■` button; it is the plain ring/disc camera control above.
- Camera API calls, capture logic, connection logic, gallery activity, and liveview rendering are unchanged.

## Layout direction

- Liveview remains the full-screen background.
- The fixed dock sits at the bottom: gallery left, 84dp shutter center, rotate right.
- The Photo/Video mode strip sits above the shutter row, matching the reference layout.
- The settings panel sits above the dock, so it does not cover the shutter.
- Photo and movie modes use Font Awesome camera/video glyphs; recording state uses a pause glyph.
- The shutter ring/inner disc are control geometry, not an icon. All semantic icons use Font Awesome.

## Verification

Executed with the local portable toolchain:

```bash
export JAVA_HOME="D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8"
export PATH="$JAVA_HOME/bin:$PATH"
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  :app:compileDebugKotlin :app:testDebugUnitTest :app:assembleDebug --console=plain
```

Results:

- `compileDebugKotlin`: success.
- `testDebugUnitTest`: success.
- `assembleDebug`: success.
- Debug APK: `artifacts/SonyLiveMonitor-0.13-ui-20261212-debug.apk`
- `versionCode=1301`, `versionName=0.13-ui-20261212`
- APK SHA-256: `256939e922bf0f7bb4ff05d9be49fd190305af287506bc0eb0da347fe4e10312`
- The APK contains `assets/fonts/fa-solid-900.ttf` (426,112 bytes) and `assets/fonts/FONT_AWESOME_LICENSE.txt`, and its `classes3.dex` contains `buildCameraDock`, `togglePanelVisibility`, `Show or hide controls`, and `CameraShutterButton`.
- The upstream `SonyLiveMonitor-v0.13.apk` is `versionCode=55` and signed with `CN=Sony Live Monitor, O=Otoniel`; the debug APK is signed with the Android Debug certificate. Android will not install the debug APK over the upstream release build. Uninstall the existing app first, then install this artifact.
- No Android device or emulator is available in this environment (`adb devices` is empty), so the final visual layout, touch ergonomics on a real screen, and camera-connected behavior are **not** hardware-verified.
