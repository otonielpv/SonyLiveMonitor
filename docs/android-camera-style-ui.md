# Android camera-style UI branch

This branch changes only the Android `SonyLiveMonitor` app presentation. It is based on the clean upstream `main` commit (`7444e93`) so it can be proposed as an independent pull request.

## Visual references

The user supplied three phone-camera references to keep the layout grounded. Copies are stored under `docs/design-references/`:

- `vivo-camera-ui-reference.png`: top icon row, 3x3 grid, focus box, focal-length strip, `拍照 / 录像 / 专业 / 抓拍` mode row, centered ring shutter, gallery entry at bottom left.
- `oppo-camera-ui-reference.png`: top function icons, zoom selector, `夜景 / 视频 / 照片 / 人像 / 更多` mode strip, orange shutter, gallery entry left, flip control right.
- `iphone-camera-ui-reference.png`: minimal top status row, grid, `.5 / 1x / 2` zoom strip, `摄影 / 慢动作 / 视频 / 照片 / 人像 / 全景` mode strip, centered ring shutter, gallery thumbnail left, flip control right.

The borrowed pattern is the camera-style **bottom dock**: gallery on the left, large centered shutter, secondary control on the right, and a compact mode strip above it. These images are visual references only; no third-party artwork or brand asset is used in the app.

## Icon source

No icons are hand-drawn. Icons come from Font Awesome Free 6 plus two user-supplied iconfont SVGs:

- Font: `android/app/src/main/assets/fonts/fa-solid-900.ttf`
- License: `android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt`
- License page: https://fontawesome.com/license/free
- Font SHA-256: `af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- License SHA-256: `9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

Glyphs used by `FontAwesomeIcons.kt`: camera (`f030`), video (`f03d`), images (`f302`), image (`f03e`), gear (`f013`), Wi-Fi (`f1eb`), play (`f04b`), pause (`f04c`), sliders (`f1de`), chevrons (`f053`/`f054`), arrows-rotate (`f021`), expand (`f065`), sun (`f185`), stopwatch (`f2f2`), adjust (`f042`), bolt (`f0e7`), and hourglass (`f254`). The glyph codepoints were checked against the bundled font's cmap.

The aperture and shutter-speed top icons use the user-supplied iconfont SVGs under `docs/icons/`, converted to Android vector drawables at `android/app/src/main/res/drawable/ic_camera_aperture.xml` and `ic_camera_shutter.xml`. No path data was invented or hand-drawn.

## Latest refinements

- Only the gear opens the full settings sheet; the four top setting buttons open only their own value strip.
- The settings sheet starts collapsed.
- Top buttons are small, circular-background-free, and evenly centered; ISO is a bold compact text label, and only the aperture vector icon uses extra padding.
- The Camera/View/App switch row has a dark rounded background; binary toggles no longer spell out on/off.
- The Connect button is shortened to Link to fit beside its Wi-Fi icon.
- The tab row has extra bottom spacing; Location became GPS with a location icon; long View labels wrap to two lines instead of truncating.
- HDMI/UVC notices are centered over the preview with an hourglass; other HUD/alerts anchor to the preview rectangle's top-left rather than the app window.
- Preview area now starts below the top bar/open panel; HUD and alerts use that rectangle. Long View labels use a two-line label/value style with no colon, and the grid reserves enough height to avoid clipping.
- The secondary menu grid uses three columns, larger button padding, and segmented rounded corner styling close to the vivo reference.
- W/T uses a smaller semi-transparent pill.
- The app is locked to portrait in the manifest; physical device rotation rotates only the liveview canvas and the icon-only buttons, including W/T. Other UI elements remain in the portrait layout.

## What changed

- `FontAwesomeIcons.kt` loads the bundled font once and provides:
  - `draw(...)` for Canvas rendering.
  - `drawable(...)` for compound drawables on existing `Button` controls, with tint support so selected/unselected states keep icons readable.
- `CameraShutterButton.kt` is a camera-style shutter control:
  - Thin amber outer ring over a dark translucent body.
  - Larger plain white inner disc in photo mode, with no glyph or camera icon.
  - Red inner disc in movie mode; no icon is drawn inside the shutter.
  - It is fixed in the bottom dock and keeps the existing `takePicture()` click path.
  - When the preview bitmap is 16:9, the dock background becomes fully transparent.
- `MainActivity.kt` presentation changes:
  - A top bar places ISO, Shutter, Aperture, Flash, and the gear controls at the top-right as Font Awesome icon buttons.
  - A top-sheet secondary menu holds the remaining camera/view/app controls; the gear toggles it on and off.
  - A semi-transparent floating W/T zoom pill sits below the preview and above the dock, following the focal-length selector style in the vivo reference.
  - The bottom camera dock contains only the `Photo` / `Video` mode strip, gallery button at left, centered shutter, and view-rotation button at right.
  - The dock has no curved border; secondary-menu grid buttons use larger gaps and fixed 42dp heights.
  - The fixed `Connecting to the camera...` message is centered over the preview: a translucent white hourglass above translucent white text.
  - Camera/View/App tabs show Font Awesome camera, sliders, and Wi-Fi icons.
- Camera API calls, capture logic, connection logic, gallery activity, and liveview rendering are unchanged.

## Layout direction

- Liveview remains the full-screen background.
- The top-right icon row is always visible, even when the top-sheet menu is hidden.
- The secondary menu opens as a top sheet, matching the vivo reference layout.
- The semi-transparent W/T zoom selector floats just above the bottom dock.
- The fixed dock sits at the bottom: gallery left, 84dp shutter center, rotate right; the mode strip is directly above the shutter row.
- The shutter ring/inner disc are control geometry, not an icon. All semantic icons use Font Awesome.

## Verification

Executed with the local portable toolchain:

```bash
export JAVA_HOME="D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8"
export PATH="$JAVA_HOME/bin:$PATH"
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  -PversionCode=1307 -PversionName=0.13-ui-20261212-7 \
  :app:compileDebugKotlin :app:testDebugUnitTest :app:assembleDebug --console=plain
```

Results:

- `compileDebugKotlin`: success.
- `testDebugUnitTest`: success.
- `assembleDebug`: success.
- Debug APK: `artifacts/SonyLiveMonitor-0.13-ui-20261212-7-debug.apk`
- `versionCode=1307`, `versionName=0.13-ui-20261212-7`
- APK SHA-256: `cd2ee996f2a7b0a6786b6fba6886781782420fb5ef048dae7017b0c2a81bb608`
- The APK contains `assets/fonts/fa-solid-900.ttf` (426,112 bytes), `assets/fonts/FONT_AWESOME_LICENSE.txt`, `res/drawable/ic_camera_aperture.xml`, and `res/drawable/ic_camera_shutter.xml`. Its `classes3.dex` contains `buildTopBar`, `topIconView`, `topIconButton`, `buildZoomBar`, `effectiveRotation`, and `applyDeviceRotation`.
- The upstream `SonyLiveMonitor-v0.13.apk` is `versionCode=55` and signed with `CN=Sony Live Monitor, O=Otoniel`; the debug APK is signed with the Android Debug certificate. Android will not install the debug APK over the upstream release build. Uninstall the existing app first, then install this artifact.
- No Android device or emulator is available in this environment (`adb devices` is empty), so the final visual layout, touch ergonomics on a real screen, and camera-connected behavior are **not** hardware-verified.
