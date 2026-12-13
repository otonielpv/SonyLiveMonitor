# Test matrix 2026-12-13 (morning batch, rev2 — screen log channel)

User feedback: HTTP channel unreliable. Rev2 adds a zero-dependency channel:
**the log tail is displayed on the camera screen inside the dialog**
(AlertDialog message is scrollable on Gingerbread). Log persists in
/data/data/<pkg>/srctrl_debug.log (app-private, survives reboots, capped at
128 KB, tail 3 KB shown).

## How to get the log (primary: photograph the screen)
1. Launch the app. The dialog now shows "Network mode (log tail below)" with
   the last ~3 KB of log as its message — scrollable, photograph it.
2. Reproduce the freeze (choose mode / observe).
3. Reboot the camera, relaunch the app: the dialog message is the PREVIOUS
   run's tail including the crash point (and "CRASH thread=..." stack if an
   uncaught exception was caught). Photograph and send.
4. C/D variants show a separate non-blocking "SRCTRL LOG TAIL" dialog at
   startup (cancelable), then continue with the preset mode.

HTTP 8099 + multi-path file writes are still present as secondary channels.

## Variants (rebuilt, new hashes)

| APK | reentry | dialog | SHA-256 (full) |
|-----|---------|--------|----------------|
| A-direct | direct call from dialog click | yes (with log tail) | 3a8615e741de2bed1d43fc12b179329026ed36eb3f774fce7403e5941ea68473 |
| B-post   | 500 ms postDelayed re-entry   | yes (with log tail) | 63099fbb4142928fad2815b39afeaa43d2d4d86e730f1a3e16c7435e3ed430d5 |
| C-sta    | preset STA=1, no mode dialog  | log-tail dialog only | e0bddc95d36f2d8edd20ff3317e687a63cab91803bc629c7e4a6481871ef4b46 |
| D-p2p    | preset P2P=2, no mode dialog  | log-tail dialog only | 1b2ca93410d3e83a2b4aff32645a907f5e5381081fcd83d318ee876d14cecc02 |

Test order: D -> C -> A -> B. Uninstall between installs.

## Interpretation
- Dialog message ends at "SR: onResume enter" on the NEXT launch -> previous
  run died before/at onResume (suspect: class-load or early crash).
- Message shows "CRASH thread=..." -> uncaught exception with stack; read it.
- C freezes while A/B dialogs would show tail ending inside
  "STA: calling handleGroupCreateSuccess" -> hang inside SSDP/WsController.
- D freezes -> poison is common to the instrumentation, compare with the
  working avcontent APK.

## Firmware facts (evidence in ufu_analysis + docs/firmware-*.txt)
- ro.build.version.sdk=10 (Android 2.3.7), model ScalarA, device dslr-diadem
- dalvik.vm.heapsize=24m
- init.rc: EXTERNAL_STORAGE=/mnt/sdcard; mkdir 0000 system system; no
  vold.fstab / dev_mount anywhere in the firmware tree
- platform.xml: WRITE_EXTERNAL_STORAGE -> gid sdcard_rw (API 10 install-time grant)
- Lifecycle: sub-state onResume is ONLY called from FakeFragment.start()
  (state add/replace); manual re-call duplicates Handler/IntentFilter/receiver
  registration (SafeBroadcastReceiver has no idempotence), re-adds APP_NETWORK
  child state, resets StateController globals, overwrites wsController without
  unbind. This is the primary suspected crash/freeze mechanism.

## Note on the other conversation
Only camera-patches/* files were touched; no git operations; the old
SonyLiveMonitor-a6000-avcontent-apmodes.apk (ca4a23e0...) is superseded by
rev2 builds.
