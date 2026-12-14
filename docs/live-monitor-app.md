# Live Monitor app — consolidated build


This branch (`feature/live-monitor-app`) is the single consolidated line for the Android/iOS `SonyLiveMonitor` app plus the camera-side SmartRemote patch. It supersedes the former feature branches.

## What it contains

1. **STA-adapted app + avContent** — the app can talk to a camera that is joined to an existing Wi-Fi network (STA) instead of requiring Wi-Fi Direct (P2P). `CameraHostRewriter` resolves the real camera host from the connected network, and `SonyCamera` exposes both the `camera` and `avContent` endpoints (`http://192.168.122.1:8080/sony/avContent`, rewritten to the actual host). The bundled camera patch (`camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`) is built from the avContent base (encodeAtPlay on, movie-model blacklist removed, `mod.sony` package, `/sony/avContent` enabled) plus the in-app STA/P2P network-mode dialog.
2. **Volume-key shutter** — pressing Volume Up/Down captures exactly like the on-screen shutter. It defaults to on and can be toggled from the App tab; see [volume-shutter.md](volume-shutter.md).
3. **Camera-style UI** — top icon row, settings sheet with Camera/View/App tabs, camera dock (gallery / ring shutter / rotate), W/T zoom bar. Icons come from Font Awesome Free + supplied iconfont SVGs; none are hand-drawn.

## UI fixes and HUD in this build

- Settings sheet overlays the preview instead of pushing it down.
- Landscape rotation uses `(rotation - deviceRotation)` so left and right landscape match the on-screen icons (no 180° flip).
- HUD shadow uses `setShadowLayer` (no more fuzzy stroke outlines or wifi-line size mismatch).
- Value strip: scrollbar hidden, short lists centered, hung directly below the top bar.
- Camera enum values are translated (flash/focus/drive/white balance/shoot mode) via `Strings.tv()`; chip labels keep translated titles.
- New HUD exposure line — **ISO, shutter, EV ±0.0, F** — white bold semi-transparent, centered above the W/T buttons.

## Build & test

```bash
cd android
JAVA_HOME=D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8 \
  ./gradlew assembleDebug testDebugUnitTest
```

Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`. Camera patch rebuild: `python camera-patches/build_ap_modes.py` (see `docs/camera-patches/apmodes-test-matrix.md`).

## Camera patch status

The camera patch is built from the scripts in [`camera-patches/`](../camera-patches/) against your own copy of Smart Remote (device-verified builds are published on the contributor fork's Releases page) and is **device-verified working** in both modes. STA requires the camera to be joined to the router **before** the patched app is started (join the access point in the camera's own Wi-Fi settings first); otherwise the STA choice stays on the connecting screen. Revision history and device verdicts: [`apmodes-test-matrix.md`](apmodes-test-matrix.md). Diagnostics instrumentation: [`slog-diagnostic-notes.md`](slog-diagnostic-notes.md).

## Known limits

- No on-device verification of the new HUD line, rotation fix and overlay in the screenshots above.
