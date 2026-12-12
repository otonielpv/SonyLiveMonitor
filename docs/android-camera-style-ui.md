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
  - White inner disc in photo mode with a Font Awesome camera glyph.
  - Red inner disc in movie mode with a video glyph; while recording it shows a pause glyph.
  - It is fixed in the bottom dock and keeps the existing `takePicture()` click path.
- `MainActivity.kt` presentation changes:
  - A new bottom camera dock with `Photo` / `Video` mode strip, gallery button at left, centered shutter, and view-rotation button at right.
  - The right dock control is view rotation, not a front/rear camera switch, because the connected Sony camera has a fixed lens. Using a fake switch would be misleading; the rotation action is real and persists.
  - The control panel is moved above the dock and uses a near-black rounded surface, thin white borders, and an amber selected accent.
  - Camera/View/App tabs show Font Awesome camera, sliders, and gear icons.
  - Gallery, Connect, Video source, Diag, and zoom controls use Font Awesome glyphs.
  - The shutter is no longer a Unicode `●`/`■` button; it is the custom camera-style control above.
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
- Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`
- APK SHA-256: `2178bfd2042f7d3058eeffe66df1ac1331d69d57547a75480b1e3bb5a835b354`
- The APK contains `assets/fonts/fa-solid-900.ttf` (426,112 bytes) and `assets/fonts/FONT_AWESOME_LICENSE.txt`.
- No Android device or emulator is available in this environment (`adb devices` is empty), so the final visual layout, touch ergonomics on a real screen, and camera-connected behavior are **not** hardware-verified.
