# Android camera-style UI branch

[Español](android-camera-style-ui_es.md) · [中文](android-camera-style-ui_zh.md)

This branch changes only the presentation of the Android `SonyLiveMonitor` app. It is based on the clean upstream `main` commit (`7444e93`) so it can be proposed as an independent pull request. Camera API calls, capture, connection and liveview logic are unchanged.

## Visual references

Three phone-camera references were supplied; copies are under `docs/design-references/`:

- `vivo-camera-ui-reference.png`: top icon row, 3x3 grid, focus box, focal-length strip, mode row, centered ring shutter, gallery entry at bottom left.
- `oppo-camera-ui-reference.png`: top function icons, zoom selector, mode strip, orange shutter, gallery left, flip control right.
- `iphone-camera-ui-reference.png`: minimal top status row, zoom strip, mode strip, centered ring shutter, gallery left, flip control right.

The borrowed pattern is the camera-style **bottom dock**: gallery left, large centered shutter, secondary control right, compact mode strip above. These images are references only; no third-party artwork is shipped in the app.

## Icon source

No icon is hand-drawn. Icons come from Font Awesome Free 6 plus two user-supplied iconfont SVGs:

- Font: `android/app/src/main/assets/fonts/fa-solid-900.ttf`
- License: `android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt` (CC BY 4.0, https://fontawesome.com/license/free)
- Font SHA-256: `af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- License SHA-256: `9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

`FontAwesomeIcons.kt` loads the font once and renders glyphs to Canvas or as tinted Drawables. The aperture and shutter-speed icons come from `docs/icons/` and are converted to `res/drawable/ic_camera_aperture.xml` and `ic_camera_shutter.xml`; no path data was invented.

## Final behaviour

- Only the gear opens the settings sheet; the other top buttons open their own value strip. The sheet starts collapsed and is physically placed below the top bar, so it cannot cover it.
- The top bar contains ISO (bold text), aperture and shutter (vector icons), flash and the gear as 34dp buttons. It paints an opaque, untransformed black background; the five icons follow physical device rotation (see platform constraint).
- Camera/View/App tabs and the Photo/Video dock modes show an inline icon + label run. The icon is centered on the label's real ink box measured with the same paint, so no per-font or per-size offset constants are needed.
- Sheet chips are 12sp single-line at a uniform 48dp height; the grid wraps its rows and reserves a 28dp bottom inset so the last row clears the rounded corner. Icon chips (HDMI, Link, Gallery, GPS, Diag) show the label left-aligned and the icon right-aligned with equal side padding.
- The HUD anchors to the preview's top-left and stays there when the sheet opens; the preview itself starts below the top bar/open sheet.
- WiFi and HDMI/UVC waiting notices use the same anchor: the fitted preview rectangle when a frame is available, otherwise the whole surface. The WiFi hint reads `(Link button in the settings panel)`.
- The bottom dock holds the Photo/Video strip, gallery left, an 84dp shutter center and the view-rotation control right. W/T stays a small translucent pill above the dock.
- The activity stays locked to portrait. Only the liveview canvas and the icon buttons rotate with the physical device; the layout does not switch to a landscape XML.
- UI text ships in English, Spanish and Chinese. The system locale selects `es` or `zh`; anything else falls back to English. Labels stay deliberately short for the narrow settings-sheet chips. The launcher name is localized too: "刀法遥控" for Chinese, "Sony Live Monitor" elsewhere.

## Platform constraint: rotated views over SurfaceView

SurfaceView makes its surface visible by punching a transparent region in the window. That region is computed from **layout positions**; a sibling drawn with **post-layout transforms** (`View.rotation`, translation, scale) may not be composited correctly over it. Rotating the top-bar icons with their parents transparent left that strip punched out: the icons were invisible but still clickable, including on a cold start while the phone was horizontal.

The fix keeps the requested rotation: the top bar itself paints an opaque black background at its layout position, and the icons rotate inside that area. The preview never draws in this strip, so the change is visually lossless. Do not remove this background or add transformed views over the SurfaceView without providing an opaque, untransformed backing.

## Files

- `FontAwesomeIcons.kt`: font loading, Canvas drawing, tinted Drawables.
- `CameraShutterButton.kt`: amber ring, white photo disc, red movie disc; keeps the existing `takePicture()` path.
- `MainActivity.kt`: imperative UI (no XML layouts), top bar, sheet, dock, HUD anchoring, device-rotation handling.
- `res/drawable/ic_camera_aperture.xml`, `ic_camera_shutter.xml`: supplied SVG icons.
- `docs/`: this file plus `_es` and `_zh` versions, design references and icon sources.

## Verification

Executed with the local portable toolchain:

```bash
export JAVA_HOME="D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8"
export PATH="$JAVA_HOME/bin:$PATH"
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  -PversionCode=2525 -PversionName=0.25-ui-20261212-25 \
  :app:compileDebugKotlin :app:assembleDebug --console=plain
```

- `compileDebugKotlin` and `assembleDebug`: success.
- Delivered device-test artifact: `artifacts/SonyLiveMonitor-0.25-ui-20261212-25-debug.apk`, SHA-256 `8aefb31128da297622669861960762ef1da70aebb345550e1b7a292719e6d92d`.
- It is debug-signed; uninstall the upstream release build before installing it.
- No emulator or adb device exists in the development environment. Portrait layout, device rotation, cold start while horizontal and sheet open/close were checked on the requester's phone. No automated UI test belongs to this branch.
