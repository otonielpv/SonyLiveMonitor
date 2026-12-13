# Test matrix 2026-12-13 — apmodes STA patch line

**Current build: `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` —
device-verified working (STA + P2P).**

SHA-256: `d22803e06d3d009f2d9ba54b74f4e291249c29a45182ac819ded3caea81319f9`

## L-series (rev12+, on top of rev11 K-memlog)

The logging architecture is unchanged (in-memory SLog ring buffer served on
`http://<camera-ip>:8099/`). Device-verification captures live in
[`../evidence/device-logs/`](../evidence/device-logs/).

| Build | Change | Device verdict |
|---|---|---|
| L-writerbuf | SLog: queue + single writer thread (old dalvik rejects `static synchronized`) | superseded |
| L2-pubbuf | writer buffer made public for cross-class access | superseded |
| L3-sotimeout | 8099 HTTP service gets `setSoTimeout(3000)` — a silent connection can no longer block the log service forever | superseded |
| L4-stahook | STA fast path: `handleWifiStateChanged` ENABLED branch (pswitch_0) clears the action filter and calls `connectStaPhase2` directly | **hard reboot** on STA — [`l4-sta-capture.txt`](../evidence/device-logs/l4-sta-capture.txt), analysis in [`../handoff/STATUS_AND_PROBLEM.md`](../handoff/STATUS_AND_PROBLEM.md) |
| L5-fieldfix | `staPhaseB` static field properly emitted into the DEX (fixes `VFY: unable to resolve static field 14485 (staPhaseB)`) | install OK |
| L6-ssid | connected-detection requires a real Wi-Fi SSID via `WifiInfo.getSSID()` (`<unknown ssid>` / `<no ssid>` / `""` rejected) | **STA flow reached NwWaitingState**: `STA IPv4 found 10.19.3.69` → fabricated `GROUP_CREATE_SUCCESS` → `ssdp enqueueStartServer ret: 1` ([`l6-sta-capture.txt`](../evidence/device-logs/l6-sta-capture.txt)). Residual: picking the mode again in a later run could still hard-reboot the camera (GraphicsHAL signal before restart) |
| **L7-ssidip** | SSID + IP ready-gate: a real SSID is required and the resolved IPv4 is kept in the static `staIp` field | **final working build on device** — STA and P2P both usable |

## Usage requirement (STA)

The camera must already be joined to the router **before** the patched Smart
Remote is started: add the access point in the **camera's own Wi-Fi settings**
first, then launch the app and choose **Keep current Wi-Fi (STA)**. Choosing
STA before the camera has associated leaves the app stuck on the connecting
screen.

---

# rev11 — K-memlog (in-memory logging à la OpenMemories-Tweak)

rev10 verdict (device): camera connected to the router WITH an IP (PC curl to
http://192.168.1.3:8099/ was answered by our HTTP thread) but the response was
"(no log yet)" — **the log file never existed: file logging NEVER worked on
this camera** (all 4 paths failed silently). UI still stuck on the P2P standby
screen.

Key reference (user-provided): OpenMemories-Tweak (ma1co) — its Logger is a
pure in-memory StringBuffer, NO file writes anywhere; it also proves on-device
that `WifiInfo.getIpAddress()` + `NetworkInfo.isConnected()` give the IP and
that action-only `Intent("com.sony.scalar.app.wifisettings.WifiSettings")`
opens the camera's Wi-Fi settings.

## rev11 change (logging architecture, Tweak-style)

- SLog is now an in-memory ring buffer (`SLog$Mem`, StringBuffer, 32 KB cap,
  synchronized append). No file I/O at all — writer thread/queue/paths/trim
  all removed (also removes a latent register-clobber bug in the old trim).
- `http://<camera-ip>:8099/` serves the buffer directly. Every heartbeat (5 s),
  poll try, dialog choice and phase transition is now visible via curl.
- Everything else unchanged from rev10 (NetworkInterface connected-check,
  WifiSettings fallback at 30 s, 10 min timeout, fabricated
  GROUP_CREATE_SUCCESS broadcast).

## Test steps (single install)

1. Uninstall previous build, install `SonyLiveMonitor-a6000-apmodes-K-memlog.apk`.
2. Launch → dialog → **Connect router (STA)**.
3. Wait ~10 s, then from the PC: `curl http://<camera-ip>:8099/`.
   The log will show exactly where the flow stands:
   - `SR: STA IPv4 found - firing GROUP_CREATE_SUCCESS` as the LAST line
     (heartbeats continue) → the broadcast chain hangs (prime suspect:
     NwStandbyState.saveConfiguration without Direct enabled) → next build
     bypasses it.
   - `SR: STA waiting DHCP, try #N` looping → camera has no IPv4 after all.
   - nothing after dialog selection → startStaConnect path issue.
4. P2P: stock behaviour.

SHA-256: 8341a48f5214e2155658d83d32bd0f1129b5cda4a971a8b3b6609363f7e63a0b

Install note: first K build failed INSTALL_FAILED_DEXOPT — SLog$Mem.append used a
StringBuffer register as int source (Dalvik verifier hard failure) and
const/16 0x8000 overflowed signed-16 (-32768, trim always true) → 0x7fff.
Register-index scanning cannot catch type confusion; only on-device dexopt can.

## Verification done (static, no device)

- Final APK re-baksmali: SLog → SLog$Mem append (w/wDirect), Http readLog →
  Mem.dump, no Writer.start in onResume.
- Register scan srctrl package 275 methods: 0 violations.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

rev9 verdict (device): camera associated to the phone hotspot (hotspot showed
the camera connected) but app stayed on STANDBY "Wi-Fi待机..." — the poll
watched `WifiInfo.getIpAddress()`, which stays 0 on this camera because DHCP
runs on the native stack (wlan_tool dhcpcd_ath0), not through Android's
WifiInfo. Association succeeded; IP-visibility did not.

## rev10 change

Connected-detection replaced: StaConnectPoll now enumerates
`NetworkInterface.getNetworkInterfaces()` (skip "lo", any non-loopback
Inet4Address = connected) — sees IPs from ANY DHCP source (Android or native
dhcpcd). Phase B simplified to always start the poll. Timeout 300 tries
(10 min); WifiSettings (with ComponentName + try/catch) opens at try 15
(30 s) as fallback.

## Test steps (single install)

1. Uninstall previous build, install `SonyLiveMonitor-a6000-apmodes-J-ipscan.apk`.
2. Dialog → **Connect router (STA)**.
3. Expected: camera associates (hotspot/router shows it) → poll finds the
   interface IPv4 → WAITING screen with router SSID → phone SSDP discovery.
4. P2P: stock behaviour.
5. Failure data: `http://<camera-ip>:8099/` while app alive.

SHA-256: 68c2f23e8ab238d352c2af1a591226cfed6bfbbbfd12cb51f60d8e4a4377ac7b

## Verification done (static, no device)

- Final APK re-baksmali: NetworkInterface/getInetAddresses/isLoopbackAddress
  present in StaConnectPoll; getIpAddress fully removed.
- Register scan srctrl package 275 methods: 0 violations.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

---

# rev9 — I-launchfix (superseded, kept for history)

rev8 verdict: **no freeze** — AlertDialog$Builder was the freeze source;
store-style plain Dialog + deferred re-entry works. Photo evidence: rev8 STA
sat on STANDBY forever — WifiSettings never appeared. Root cause: store's
startSettings does `Intent(action).setComponent(ComponentName(
"com.sony.scalar.app.wifisettings", "...WifiSettingsActivity"))`; we passed
the action only → resolution threw → SafeBroadcastReceiver swallowed it →
poll never started. rev9 = poll starts immediately; WifiSettings (action +
ComponentName + try/catch) at try 15; fatal at 150. Store mechanism
confirmed: ScalarAMarketStarter (WifiEnabler + showStatus "正在连接
SSID:AirStation" + updateConnectionState + startBrowser) does NOT connect
itself — the SYSTEM auto-reconnects to the saved AP.

rev8 verdict (device): **no freeze** — AlertDialog$Builder was the freeze
source; store-style plain Dialog + deferred re-entry works. Photo evidence:
rev8 STA sat on the STANDBY screen ("Wi-Fi待机...") forever — the system
WifiSettings UI never appeared.

## rev9 diagnosis + fix

Store mechanism confirmed (ScalarAMarketStarter): WifiEnabler (just enables
Wi-Fi) + own progress screen ("正在连接... SSID:AirStation" = showStatus) +
connection-state receiver + startBrowser. **The store does not connect by
itself — the SYSTEM auto-reconnects to the saved AP once Wi-Fi is on.**
startSettings() is only a fallback and it does `Intent(action).setComponent(
ComponentName("com.sony.scalar.app.wifisettings",
"com.sony.scalar.app.wifisettings.WifiSettingsActivity"))` — we passed the
action only; resolution threw, SafeBroadcastReceiver swallowed it, poll never
started → standby forever.

rev9: phase B = IP check → if IP: fire GROUP_CREATE_SUCCESS; else start
StaConnectPoll immediately; poll opens WifiSettings (action + **ComponentName**
+ try/catch, logged) at try 15 (30 s) if still no IP; fatal at try 150 (5 min).
System auto-reconnect handles the normal case; 图三 menu appears only when no
saved profile exists.

## Test steps (single install)

1. Uninstall previous build, install `SonyLiveMonitor-a6000-apmodes-I-launchfix.apk`.
2. Dialog (plain list, d-pad+OK) → **Connect router (STA)**.
3. Expected: short "Wi-Fi待机" → system auto-connects to saved AP (e.g.
   AirStation) → app jumps to WAITING screen with router SSID → phone SSDP.
   If no saved AP: after ~30 s the native 网络设置 menu (WPS按压/访问点手动
   设置/热点) opens — connect there; app continues automatically.
4. P2P: stock behaviour like avcontent build.
5. Failure data: `http://<camera-ip>:8099/` while app alive.

SHA-256: d6230d8e6c0f5506d2bb31b26637eebd3196ab6245c878e0037167b1d8e77c75

## Verification done (static, no device)

- Final APK re-baksmali: launchWifiSettings with explicit ComponentName +
  try/catch present; StaConnectPoll calls access$launchSettings at try 15;
  phase B starts poll without launching UI.
- Register scan srctrl package 275 methods: 0 violations.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

## Open question (user): native Scalar menu UI for the mode chooser

图三 (网络设置: WPS按压/访问点手动设置/热点) IS com.sony.scalar.app.wifisettings
— the native menu our STA flow opens; native look already arrives there.
Converting OUR chooser to a native Scalar layout needs new layout resources
(apktool resource rebuild on this firmware is high risk) — deferred until STA
works end-to-end.
