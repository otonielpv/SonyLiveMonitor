# Documentation index

Chinese version: [`README_zh.md`](README_zh.md) · [Español](README_es.md)

Every living document exists in English (base name), Chinese (`_zh`) and
Spanish (`_es`) with identical filenames except for the suffix. Raw evidence
files, scripts and decompilations are kept in their original language and are
not translated.

Start here:

- Install the camera patch + phone app → [Getting started](#getting-started)
- What the app can do → [App features](#app-features)
- How the camera-side patch works → [Camera patch (SmartRemote 4.30)](#camera-patch-smartremote-430)
- How the firmware was reverse-engineered → [Firmware analysis](#firmware-analysis)

## Getting started

| Document | Content |
|---|---|
| [`getting-started/installer-guide.md`](getting-started/installer-guide.md) | One-button desktop installer: patch the camera without any command line. |
| [`getting-started/a6000-live-monitor-guide.md`](getting-started/a6000-live-monitor-guide.md) | Full manual: every step by hand, troubleshooting, reference if something fails. |

## App features

| Document | Content |
|---|---|
| [`app/live-monitor-app.md`](app/live-monitor-app.md) | The consolidated app build: STA-adapted app + avContent, volume-key shutter, camera-style UI, HUD exposure line. |
| [`app/android-camera-style-ui.md`](app/android-camera-style-ui.md) | Android camera-style UI: layout references, icon sources, behaviour details. |
| [`app/volume-shutter.md`](app/volume-shutter.md) | Volume-key shutter design and tests. |
| [`app/ap-infrastructure-mode.md`](app/ap-infrastructure-mode.md) | Phone-side STA/infrastructure support: `CameraHostRewriter` and host rewriting when the camera is on a router instead of its own hotspot. |

## Camera patch (SmartRemote 4.30)

Build artifacts live in [`camera-patches/`](../camera-patches/); the current
device-verified build is `SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`.

| Document | Content |
|---|---|
| [`camera-patches/smartremote-4.30-ap-mode-analysis.md`](camera-patches/smartremote-4.30-ap-mode-analysis.md) | Pre-implementation static analysis: why stock 4.30 cannot keep an existing connection (evidence levels, hashes, call chains). |
| [`camera-patches/smartremote-4.30-ap-mode-implementation.md`](camera-patches/smartremote-4.30-ap-mode-implementation.md) | The implemented dual-mode patch: dialog, STA_KEEP/P2P branches, build + verification pipeline. |
| [`camera-patches/smartremote-4.30-ui-analysis.md`](camera-patches/smartremote-4.30-ui-analysis.md) | 4.30 UI/entry-point analysis: Wi-Fi restart and automatic GO creation on launch. |
| [`camera-patches/apmodes-test-matrix.md`](camera-patches/apmodes-test-matrix.md) | Test matrix and device verdicts for every patch revision (A…L7); L7 is the verified working build. |
| [`camera-patches/slog-diagnostic-notes.md`](camera-patches/slog-diagnostic-notes.md) | SLog instrumentation notes: log channels, heartbeat, crash capture. |

## Firmware analysis

| Document | Content |
|---|---|
| [`firmware/firmware-a6000-3.21-analysis.md`](firmware/firmware-a6000-3.21-analysis.md) | Firmware 3.21 report: UFU container, decryption, partition layout, Android 2.3.7 subsystem, Wi-Fi/P2P/STA architecture. |
| [`firmware/firmware-analysis-methodology.md`](firmware/firmware-analysis-methodology.md) | Reproducible methodology: read-only rules, tools, unpack procedure, DEX analysis, evidence levels, on-device log channel. |
| [`firmware/firmware-wifi-settings-review.md`](firmware/firmware-wifi-settings-review.md) | Wi-Fi settings review: the camera's native capability to join a normal AP. |

## Evidence (not translated)

[`evidence/README.md`](evidence/README.md) indexes the compact repo-safe
evidence: firmware config and manifests, the `wlan_tool` embedded script,
call-graph extracts, parsing scripts and
[device capture logs](evidence/device-logs/) (L4/L6 STA verifications).

## Reference apps

[`reference-apps/`](reference-apps/) holds decompiled system apps used as
reference implementations: `ScalarWebAPIDdService` (system SSDP
device-description service, `IDdService` AIDL) and `ScalarAMarket`.

## Handoff archive (archival records, Chinese)

Point-in-time records from the STA-reboot debugging session (L4 state), kept
verbatim as history:

- [`handoff/STATUS_AND_PROBLEM.md`](handoff/STATUS_AND_PROBLEM.md) — status, reboot evidence, hypotheses, constraints.
- [`handoff/PROMPT_FOR_AI.md`](handoff/PROMPT_FOR_AI.md) — the handoff brief.
- [`handoff/smali_ref/`](handoff/smali_ref/) — reference smali (`SRCtrlRootState`, `SsdpDevice`, `ServerConf`, `SsdpDeviceJni`); the authoritative patch logic is `camera-patches/build_ap_modes.py`.

## Design references & icons

- [`design-references/`](design-references/README.md) — phone-camera UI screenshots used as layout references (not shipped in the app).
- [`icons/`](icons/README.md) — user-supplied SVG icons converted to VectorDrawables.

## Release notes

[`RELEASE_NOTES.md`](RELEASE_NOTES.md) — per-version changes and download lists.
