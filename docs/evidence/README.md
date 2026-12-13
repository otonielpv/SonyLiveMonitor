# Static-analysis evidence

This directory contains compact evidence used by the Smart Remote 4.30 / firmware reports. It is intentionally limited to text files and small scripts; the 213 MB firmware payload, decrypted firmware images, extracted DEX files, and 41 MB raw call graphs remain outside the repository and can be regenerated from the documented commands.

| File | Source | Purpose |
|---|---|---|
| `firmware-config.yaml` | `ufu_analysis/unpacked/config.yaml` | Firmware 3.21 model/version/cryptographic configuration. |
| `wlan-tool-embedded-script.txt` | `ufu_analysis/wlan_tool_embedded_script.txt` | Embedded `wlan_tool` script showing STA/P2P interfaces and `dhcpcd` behavior. |
| `firmware-smartremote-2.11-AndroidManifest.xml` | firmware unpack (`app/SmartRemote.apk`) | Decoded manifest of the firmware-bundled Smart Remote 2.11. |
| `firmware-scalara-hotspot-AndroidManifest.xml` | firmware unpack (`app/ScalarAHotspot.apk`) | Decoded manifest of the on-camera hotspot status app. |
| `smartremote-4.30-AndroidManifest.xml` | `analysis_430/ui/apk/AndroidManifest.xml` | Decoded manifest of the original 4.30 APK. |
| `smartremote-4.30-ui-report.md` | `analysis_430/ui/report_ui_430.md` | Original UI/entry-point report; Chinese source kept as `smartremote-4.30-ui-report_zh.md`. |
| `callgraph-detail.txt` | `analysis_430/callgraph/detail.txt` | Selected call chains around `SRCtrlRootState`. |
| `callgraph-comparison.txt` | `analysis_430/callgraph/comparison.txt` | Original vs patched normalized method comparison. |
| `device-logs/l4-sta-capture.txt` `device-logs/l5-sta-capture.txt` `device-logs/l6-sta-capture.txt` `device-logs/l6-buf-dump.txt` | on-camera logcat / 8099 memory-log captures | Device-verification logs of the L-series STA patch runs. |
| `scripts/` | Parsing scripts from `analysis_430/` | Tools used to produce the DEX/manifest/call-graph evidence. |

The firmware unpack notes and network-stack inspection output are stored in
this directory as `firmware-a6000-3.21-ufu-analysis.txt` and
`smartremote-4.30-netstack-inspect.txt`; decompiled reference apps
(`ScalarWebAPIDdService`, `ScalarAMarket`) live in `../reference-apps/`.
Device-verification captures of the L-series patch runs are under
[`device-logs/`](device-logs/) (see `../camera-patches/apmodes-test-matrix.md`).
