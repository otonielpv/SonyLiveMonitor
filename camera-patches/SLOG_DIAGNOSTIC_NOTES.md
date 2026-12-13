# SLog file-logging instrumentation (diagnostic build)

## Log locations (dual-path, both written on every line)
1. `/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log` — always writable
   (base APK writes its DD file there too). This is the fallback that worked
   in the previous run even though nothing appeared on the sdcard.
2. `/mnt/sdcard/srctrl_debug.log` — only usable when an SD card is inserted.
   Empty before = no card or read-only mount; NOT a sign instrumentation ran
   zero times.

## Retrieving the log without adb / root
- First run test. If freeze occurs, power-cycle, then re-launch the app ONCE
  and immediately exit — this adds fresh entries proving the file exists.
- The data-dir copy lives in app-private storage. Two ways to get it out:
  a) adia64: check whether the device exposes app data dirs.
  b) If the camera exposes the app's /data/data via any OEM debug service,
     use it; otherwise the sdcard path is the practical channel — insert a
     formatted card and the same lines land there automatically.


## What was added (diagnostic build on top of the apmodes dialog patch)
- `SLog.smali`: timestamp + thread-name lines, append mode, fail-safe.
- `SLog$Heartbeat`: daemon thread, writes `heartbeat alive #N` every 5 s.
  Distinguishes "process alive but hung" (heartbeats continue) from
  "process dead" (heartbeats stop) when the camera freezes.
- Crash capture: `AppUncaughtExceptionHandler.uncaughtException` now writes
  `CRASH thread=<name>` + full stack trace to the same log before returning.
- Instrumented (entry + key returns/branch decisions):
  SRCtrlRootState `<init>`, onResume (enter, dialog-shown, wifi branch,
  startStaServices call/return), onPause, handleEvent (action),
  handleWifiStateChanged(state), handleDirectStateChanged(current),
  handleGroupCreateSuccess (enter + ssdp enqueueStartServer ret +
  wsController.start ret), handleGroupCreateFailure(err),
  handleStationConnected/Disconnected, startGroupOwner,
  startStaServices (before/after handleGroupCreateSuccess),
  goToFatalErrorState, delayedGoToFatalErrorState, invokeFinishProcess,
  notifyStatus, NetworkModeDialog.show, dialog click (item index).

## Verification done
- Built via build_ap_modes.py (apktool d -r -> smali patches -> b -> SignV1 -> zipalign).
- Static token verify passed; apksigner verify (v1 JAR) passed.
- Final APK re-baksmali'd; all 30 methods in SRCtrlRootState scanned for
  out-of-range raw v-registers after .locals bumps: 0 issues.
- SHA-256: ca4a23e0557ea858b91c59afcc5c95fe2e8fb6af1edf7bfe44bb0cd2f57c15d1

## Test protocol (single install)
1. Install, launch app. Dialog appears.
2. Choose one mode; reproduce the freeze.
3. Power-cycle camera if needed, copy `/mnt/sdcard/srctrl_debug.log` out
   via adia64 (mass storage).
4. Key interpretation:
   - log ends with heartbeats -> main thread hung (record last real line)
   - `CRASH thread=...` present -> uncaught exception with stack trace
   - nothing after `SR: onResume enter` -> freeze inside onResume
   - `STA: calling handleGroupCreateSuccess` without `returned` ->
     hang inside SSDP/WebAPI server start

## Implementation notes
- New code lives in camera-patches/_slog_patch.py; build_ap_modes.py calls
  write_slog_classes / patch_uncaught_handler / patch_slog_entries inside
  patch_tree, plus explicit SLog calls in onResume/startStaServices/dialog.
- Ordering constraint: patch_slog_entries must run after patch_on_resume_dialog
  but its entry() insertions must not break later patch_* anchors
  (handleGroupCreateFailure entry log goes right after .prologue for that reason).
- Anchor gotchas hit: enqueueStartServer signature is
  (ServerConf; SsdpDevice$DdStatusListener;)Z; patch_on_resume_dialog's
  anchor is the original prologue, not the post-dialog text.
