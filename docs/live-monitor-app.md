# Live Monitor app — consolidated build

[Español](live-monitor-app_es.md) · [中文](live-monitor-app_zh.md)

This branch (`feature/live-monitor-app`) is the single consolidated line for the Android/iOS `SonyLiveMonitor` app plus the camera-side SmartRemote patch. It supersedes the former feature branches.

## What it contains

1. **STA-adapted app + avContent** — the app can talk to a camera that is joined to an existing Wi-Fi network (STA) instead of requiring Wi-Fi Direct (P2P). `CameraHostRewriter` resolves the real camera host from the connected network, and `SonyCamera` exposes both the `camera` and `avContent` endpoints (`http://192.168.122.1:8080/sony/avContent`, rewritten to the actual host). The bundled camera patch (`camera-patches/SonyLiveMonitor-a6000-avcontent-apmodes.apk`) is built from the avContent base (encodeAtPlay on, movie-model blacklist removed, `mod.sony` package, `/sony/avContent` enabled) plus the in-app STA/P2P network-mode dialog.
2. **Volume-key shutter** — pressing Volume Up/Down captures exactly like the on-screen shutter. It is always on; see [volume-shutter.md](volume-shutter.md).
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

Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`. Camera patch rebuild: `python camera-patches/build_ap_modes.py` (see `camera-patches/TEST_MATRIX_20261213.md`).

## Known limits

- No on-device verification of the new HUD line, rotation fix and overlay in the screenshots above.
- The camera-side network-mode dialog and the re-entered `onResume` path are still under diagnosis; see `camera-patches/SLOG_DIAGNOSTIC_NOTES.md`.
