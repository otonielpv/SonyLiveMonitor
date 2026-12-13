---
title: a6000 diagnostic build 2026-12-13 morning batch
category: others
---

Sony a6000 (ILCE-6000) OpenMemories firmware evidence (local dump:
ufu_analysis/unpacked/firmware.tar_unpacked):

- 0700_part_image/dev/nflasha16 = Android system partition.
  build.prop: ro.build.version.sdk=10, release=2.3.7, model=ScalarA,
  device=dslr-diadem, dalvik.vm.heapsize=24m,
  dalvik.vm.stack-trace-file=/data/anr/traces.txt
- nflasha15 = ramdisk. init.rc: EXTERNAL_STORAGE=/mnt/sdcard;
  mkdir /mnt/sdcard 0000 system system; symlink /mnt/sdcard /sdcard.
- etc/permissions/platform.xml maps WRITE_EXTERNAL_STORAGE -> gid sdcard_rw.
- No vold.fstab / dev_mount anywhere in the firmware tree; the vold binary
  has standard FAT/ASEC strings but no config file.
- nflasha3 = kernel; nflasha7 = Sony Linux rootfs (has mnt/sdcard empty dir).

Public ecosystem facts (docodethatmatters, Sony-PMCA-RE):
- a6000 is first-gen PMCA: Android 2.3.7 subsystem; accepts debug/release
  self-signed APKs; OpenMemories:Tweak can enable telnet/adb for a root shell.
- Sony-PMCA-RE issue #760: alpha 7R II boot loop after installing a
  third-party PMCA app.
- "adia64" the user mentioned = AIDA64 system info tool.

Framework lifecycle facts (from _tools/basecheck_smali smali):
- Sub-state onResume is called ONLY from FakeFragment.start() when the state
  is added/replaced; no framework path re-resumes an active child state.
- AppRoot.onPause -> onShutdown -> root.remove() destroys the whole state
  tree; on resume onSystemReady rebuilds a fresh RootContainer/SRCtrlRootState.
- Manual re-entry of SRCtrlRootState.onResume (e.g. from a dialog click)
  duplicates receiver registration (SafeBroadcastReceiver has no idempotence),
  re-adds the APP_NETWORK child state, resets StateController globals, and
  overwrites the static wsController without unbind - primary suspect for the
  freeze/reboot on both STA and P2P selection.
- 0x12345679 = STATE_TREE_CHANGED; both State.onResume and State.onPause post
  it to the front of the AppRoot handler queue.
