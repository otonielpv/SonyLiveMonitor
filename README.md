# SonyLiveMonitor

Low-latency wireless monitor for the **Sony a6000** (and other cameras with the
Sony Camera Remote API) — a lightweight alternative to Imaging Edge.

Live view on your phone that **keeps running while the camera records video**,
plus in-app access to the camera's SD card so you can browse shots and pull
JPEG **or RAW/ARW** straight to your phone.

*[Léeme en español](README_es.md)*

---

## Quick start

**1. Patch the camera** — download the installer, connect the camera over USB,
press one button. No command line, no Python, no PMCA-RE setup.

| System | File |
|---|---|
| Windows | `SonyLiveMonitor-Installer-vX.Y-windows.exe` |
| macOS | `SonyLiveMonitor-Installer-vX.Y-macos.dmg` |
| Linux | `SonyLiveMonitor-Installer-vX.Y-linux` |

**2. Install the phone app** — `SonyLiveMonitor-vX.Y.apk` on Android, or build
the iOS app in Xcode.

**3. Connect** — open *Applications → SonyLiveMonitor* on the camera and join
its `DIRECT-xxxx:ILCE-6000` Wi-Fi from the phone.

All files are on the
[Releases page](https://github.com/otonielpv/SonyLiveMonitor/releases/latest).

📖 **[Quick install guide](docs/installer-guide.md)** — start here.
🔧 **[Manual guide](docs/a6000-live-monitor-guide.md)** — every step by hand, and
the reference if something fails.

> ⚠️ Replacing an in-camera app relies on reverse-engineered tools and is not an
> official Sony method. It is reversible: the installer ships Sony's original app
> and puts it back with one button. Use at your own risk.

---

## Components

| Piece | Where it runs | What it is |
|---|---|---|
| **Desktop installer** (`installer/`) | Windows / macOS / Linux | Detects the camera over USB and installs the patched Smart Remote |
| **Patched Smart Remote** (`camera-patches/`) | On the camera | Smart Remote with `avContent` enabled plus a startup **network-mode dialog** — Wi-Fi Direct (P2P, stock hotspot) or STA (camera joins your router) — so the card gallery and RAW download work |
| **Android app** (`android/`) | Android phone | The main monitor. Validated on a real a6000: ~25 fps, ~5 ms frame age |
| **iOS app** (`ios/`, SwiftUI) | iPhone | Full port of the Android app |
| **Python prototype** (root) | Desktop | Useful for diagnostics and development |

> **Camera patch sources.** This repository ships only the patch **build
> scripts** (`camera-patches/build_ap_modes.py`, `_slog_patch.py`,
> `SignV1.java`), which you run against your own copy of Sony's Smart Remote
> Control. The device-verified patched build and the full reverse-engineering
> notes are maintained in the contributor's repository:
> <https://github.com/xRetia/SonyLiveMonitor>. No Sony binaries are redistributed
> here.

To build the camera-side network-mode picker with Sony's native ScalarUI, pass
`--native-ui` to the build script. The script reuses the Wi-Fi icon resource that
already exists in the original Smart Remote APK
(`camera-patches/SmartRemote-a6000-original-v4.30.apk`) and draws the footer
background in code; no image asset or PNG is generated.

---

## Features

- **Full-screen live view** with a HUD (fps, frame age, dropped frames). On
  Android a second line shows the camera Wi-Fi signal, channel and how many
  nearby networks overlap it.
- **Optional wired HDMI monitor** on Android USB-OTG and USB-C iPads: connect
  the camera's Micro-HDMI Type-D output through a UVC HDMI capture device and
  select `App > Video: HDMI`. Wi-Fi can remain connected for camera controls.
- **Live view keeps running while recording** — press MOVIE on the camera, or
  start recording from the app, and keep monitoring on the phone.
- **Exposure meter** computed from the live view: luminance histogram, EV
  deviation from mid-grey and clipping percentage. (Sony's API does not expose
  the camera's internal meter.)
- **Focus peaking** computed on the phone, with configurable colour and
  sensitivity — works with fully manual lenses too.
- **Framing grids**: thirds, thirds + diagonals, or centre cross.
- **Camera controls**: ISO, shutter, aperture, EV compensation, white balance,
  drive mode, flash, timer, powered zoom and shutter release. Available values
  are queried from the camera according to the mode dial. The a6000 does not
  expose remote burst/drive selection, so the app reports that limitation.
- **Touch focus** by tapping the image (`setTouchAFPosition`) when exposed by
  the camera; the a6000 does not provide it during video recording.
- **Mirror preview** for filming yourself while watching the monitor. It only
  transforms the preview — the recording is never flipped — and touch focus is
  corrected automatically while active.
- **Tabbed control panel** (`Camera`, `View`, `App`) that keeps the live view
  size stable; the last tab is remembered.
- **Camera card gallery** (`avContent`): browse everything on the SD card,
  including shots taken with the physical shutter. Paged thumbnails, full-screen
  viewer with pinch-zoom and swipe between shots.
- **Download JPEG or RAW/ARW** with multi-select, a progress dialog and a
  choosable destination folder. Always an explicit action.
- **Optional phone GPS geotagging for full-resolution JPEG and Sony ARW.** Enable
  `Location` before shooting. While connected, Sony camera events freeze the
  latest phone position at the instant of a physical or in-app shutter release;
  downloaded files are then matched by capture time and receive standard GPS
  metadata without resizing or recompressing image data.
  Files on the camera card are never modified, and a download is left unchanged
  when no recent location matches it.
- **Delete from the card** with a second confirmation, where the camera reports
  API support.
- **Automatic reconnection**, including re-binding to the active Wi-Fi.

Android saves to `Download/SonyLiveMonitor`; iOS saves to the Files app under
*Sony Live Monitor*. Either can be pointed at a folder you pick.

### STA mode — camera joins your Wi-Fi network

At startup the patched Smart Remote offers a network-mode dialog: **Wi-Fi
Direct (P2P)** — the stock behaviour, the camera broadcasts its own
`DIRECT-xxxx` hotspot — or **Keep current Wi-Fi (STA)**, where the camera joins
an existing router as a client and the phone talks to it over that network.
STA mode is what makes demanding setups possible:

- **Fighting urban interference.** The camera's internal hotspot is weak, and
  in dense city areas the 2.4 GHz band is saturated — remote live view stutters
  or will not connect. Put a dual-band router between camera and phone: the
  camera connects on 2.4G (better range and penetration), the phone on
  5.8G (clean, fast). The router decouples the two links and each side gets
  the better band.
- **Cameras on jibs and RC aircraft.** The camera can be mounted on a camera
  jib or a model aircraft where the phone cannot follow, and the link is
  carried by a high-power Wi-Fi base station — impossible with the stock
  hotspot.
- **Multi-camera sets.** One high-power router covers the whole set; every
  camera runs the patched Smart Remote in STA mode and each phone on the same
  network manages its own camera — one network, all cameras under unified
  control.

> ⚠️ **Important:** STA requires the camera to already be connected to the
> router. First add the access point in the **camera's own Wi-Fi settings**,
> then launch the patched Smart Remote and choose STA. If you choose STA before
> the camera has joined the network, it stays stuck on the connecting screen.
>
> **Smartphone hotspot:** if the camera joins a phone hotspot, turn the phone's
> Wi‑Fi off after setup and enter the camera IP manually in the phone app with
> the **LINK** button. SSDP discovery is not usable in that setup. With a
> normal router, SSDP discovery works with or without Internet access.

### HDMI capture setup

The camera's Micro/Multi-USB port does not carry video. Use this chain instead:

`camera Micro-HDMI Type-D -> HDMI cable -> UVC capture device -> USB-C/OTG device`

Set `HDMI Info. Display` to `Off` for a clean image and start with HDMI output at
1080p for the widest capture-device compatibility. Android requires USB host/OTG.
On Apple devices this feature requires a USB-C iPad running iPadOS 17 or later;
iPhone is not supported. The capture device supplies video only, so keep the
camera Wi-Fi connected when ISO, focus, shutter and card-gallery controls are needed.

---

## How it works

In **Smart Remote Control** mode the patched camera app exposes a JSON-RPC API,
either from its own Wi-Fi Direct access point or — in STA mode — from the
router network it joined. SSDP discovery returns the real camera address and
the app rewrites the legacy `192.168.122.1` host (see
[ap-infrastructure-mode.md](docs/ap-infrastructure-mode.md)). The app:

1. Discovers the endpoint over SSDP (or uses
   `http://192.168.122.1:8080/sony/camera`).
2. Calls `startRecMode` + `startLiveview` to get the stream URL.
3. Reads the JPEG frame stream over a raw socket (`TCP_NODELAY`) on a dedicated
   thread that **keeps only the most recent frame** — stale frames are dropped
   rather than queued, which is what avoids accumulated lag.
4. Renders with the frame age and drop count on screen.

---

## Building from source

### Android

```
cd android
gradle :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Release APKs attached to `v*` tags are signed with a stable key so Android
allows upgrades. Configure these GitHub Actions secrets:
`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`,
`ANDROID_KEY_PASSWORD`.

> Keep that key. If it is lost or changed, Android will require uninstalling the
> previous version first. APKs published earlier as `debug` use a different
> signature and also need one uninstall before the first stable release.

### iOS

Open `ios/SonyLiveMonitor.xcodeproj` in Xcode, set your signing Team under
*Signing & Capabilities*, select your iPhone and Run. With a free account you
must trust the profile on the phone the first time
(*Settings → General → Device Management*).

### Desktop installer

See [`installer/README.md`](installer/README.md). Note that PMCA-RE is **not**
pip-installable and must be cloned:

```
git clone --branch v0.18 https://github.com/ma1co/Sony-PMCA-RE.git installer/pmca-re
pip install -r installer/requirements.txt
python installer/installer.py
```

### Python prototype

```
pip install -r requirements.txt
python monitor.py
```

| Option | Description |
|---|---|
| `--endpoint URL` | Skip SSDP discovery (faster start) |
| `--size L` | Request a larger live view if the camera supports it |
| `--scale 2` | Window scale factor (default 2x) |
| `--no-hud` | Hide the fps/latency overlay |

Quit with `q` or `ESC`.

- `sony_camera.py` — SSDP discovery and JSON-RPC API client.
- `liveview_stream.py` — live view container parser with the "latest frame only"
  strategy.
- `monitor.py` — display window with the performance HUD.

---

## iOS differences

- You must join the camera's `DIRECT-xxxx` network from *Settings → Wi-Fi*
  before using the app; iOS cannot do it programmatically. The **Wi-Fi** button
  shows the instructions.
- iOS asks for **Local Network** permission the first time — it must be allowed
  or the camera is unreachable.

---

*SonyLiveMonitor is an independent project and is not affiliated with or
endorsed by Sony. "Sony" and "a6000" are trademarks of their respective owner.
The installer builds on [PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) (MIT)
by ma1co.*
