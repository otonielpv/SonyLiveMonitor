# Android camera-style UI branch

This branch changes only the Android `SonyLiveMonitor` app presentation. It is based on the clean upstream `main` commit (`7444e93`) so it can be proposed as an independent pull request.

## Visual references

The bottom control layout follows common smartphone camera patterns:

- iPhone camera UI reference: [App Store screenshot](http://is4-ssl.mzstatic.com/image/thumb/Purple128/v4/54/ec/a7/54eca7a5-35ee-73b6-aa99-60b224717b67/mzl.qzcyiiyn.png/784x1392bb.png). The shutter is centered, the gallery entry sits on the left, and mode/settings controls sit on the right.
- Pixel camera UI reference: [Pixel 8 camera screenshot](http://s1.link-nemo.com/net/attach/transfer?url=https%3A%2F%2Fimg.ithome.com%2Fnewsuploadfiles%2F2023%2F8%2Fc08bd4ff-5e97-4116-a42e-e6a778a4a289.png%3Fx-bce-process%3Dimage%2Fformat%2Cf_auto&compress=false). The mode strip is compact and the capture control is visually dominant.

The borrowed pattern is the camera-style **bottom control area**, not any app-specific branding or artwork.

## Icon source

No icons are hand-drawn. Icons come from Font Awesome Free 6:

- Font: `android/app/src/main/assets/fonts/fa-solid-900.ttf`
- License: `android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt`
- License page: https://fontawesome.com/license/free
- Font SHA-256: `af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- License SHA-256: `9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

Glyphs used by `FontAwesomeIcons.kt`: camera (`f030`), video (`f03d`), images (`f302`), image (`f03e`), gear (`f013`), Wi-Fi (`f1eb`), play (`f04b`), pause (`f04c`), sliders (`f1de`), chevrons (`f053`/`f054`), and expand (`f065`). The glyph codepoints were checked against the bundled font's cmap.

## What changed

- `FontAwesomeIcons.kt` loads the bundled font once and provides:
  - `draw(...)` for Canvas rendering.
  - `drawable(...)` for compound drawables on existing `Button` controls, with tint support so selected/unselected states keep icons readable.
- `CameraShutterButton.kt` is a camera-style shutter control:
  - White outer ring over a dark translucent body.
  - White inner disc in photo mode with a Font Awesome camera glyph.
  - Red inner disc in movie mode with a video glyph; while recording it shows a pause glyph.
  - It keeps the existing drag-to-reposition behavior and the existing `takePicture()` click path.
- `MainActivity.kt` presentation changes:
  - The panel uses a near-black rounded surface, thinner white borders, and an amber selected accent instead of the previous green styling.
  - Camera/View/App tabs show Font Awesome camera, sliders, and gear icons.
  - The mode chip is now a compact `Photo` / `Video` pill with the matching Font Awesome glyph.
  - Gallery, Connect, Video source, Diag, and zoom controls use Font Awesome glyphs.
  - The shutter is no longer a Unicode `●`/`■` button; it is the custom camera-style control above.
  - The shutter defaults to horizontal center just above the panel, and is clamped to the liveview area instead of the panel.
- Camera API calls, capture logic, connection logic, gallery activity, and liveview rendering are unchanged.

## Layout direction

- Liveview remains the full-screen background.
- The bottom panel stays translucent so the liveview remains visible around it.
- The large shutter is the dominant control, centered above the panel in the liveview area.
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
- APK SHA-256: `aba5fdf1089f661478ccd62ffb86bc17e0a6be569b4b2b3126c86453f68b7251`
- The APK contains `assets/fonts/fa-solid-900.ttf` (426,112 bytes) and `assets/fonts/FONT_AWESOME_LICENSE.txt`.
- No Android device or emulator is available in this environment (`adb devices` is empty), so the final visual layout, touch ergonomics on a real screen, and camera-connected behavior are **not** hardware-verified.
