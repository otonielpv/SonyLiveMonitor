# Static-analysis evidence

This directory contains compact evidence used by the Smart Remote 4.30 / firmware reports. It is intentionally limited to text files and small scripts; the 213 MB firmware payload, decrypted firmware images, extracted DEX files, and 41 MB raw call graphs remain outside the repository and can be regenerated from the documented commands.

| File | Source | Purpose |
|---|---|---|
| `firmware-config.yaml` | `ufu_analysis/unpacked/config.yaml` | Firmware 3.21 model/version/cryptographic configuration. |
| `wlan-tool-embedded-script.txt` | `ufu_analysis/wlan_tool_embedded_script.txt` | Embedded `wlan_tool` script showing STA/P2P interfaces and `dhcpcd` behavior. |
| `smartremote-4.30-AndroidManifest.xml` | `analysis_430/ui/apk/AndroidManifest.xml` | Decoded manifest of the original 4.30 APK. |
| `smartremote-4.30-ui-report.md` | `analysis_430/ui/report_ui_430.md` | Original UI/entry-point report; Chinese source kept as `smartremote-4.30-ui-report_zh.md`. |
| `callgraph-detail.txt` | `analysis_430/callgraph/detail.txt` | Selected call chains around `SRCtrlRootState`. |
| `callgraph-comparison.txt` | `analysis_430/callgraph/comparison.txt` | Original vs patched normalized method comparison. |
| `scripts/` | Parsing scripts from `analysis_430/` | Tools used to produce the DEX/manifest/call-graph evidence. |

The firmware unpack notes and network-stack inspection output are already stored as `docs/firmware-a6000-3.21-ufu-analysis.txt` and `docs/smartremote-4.30-netstack-inspect.txt`.
