# 静态分析证据

English version: [README.md](README.md) · 本文件 · [Español](README_es.md)

本目录包含 Smart Remote 4.30 / 固件报告所使用的精简证据。刻意只保留文本文件和小脚本；213 MB 的固件载荷、解密后的固件镜像、提取出的 DEX 文件以及 41 MB 的原始调用图均不入库，可按文档记载的命令重新生成。

| 文件 | 来源 | 用途 |
|---|---|---|
| `firmware-config.yaml` | `ufu_analysis/unpacked/config.yaml` | 固件 3.21 的型号/版本/加密配置。 |
| `wlan-tool-embedded-script.txt` | `ufu_analysis/wlan_tool_embedded_script.txt` | 内嵌的 `wlan_tool` 脚本，展示 STA/P2P 接口及 `dhcpcd` 行为。 |
| `firmware-smartremote-2.11-AndroidManifest.xml` | 固件解包（`app/SmartRemote.apk`） | 固件内置 Smart Remote 2.11 的解码清单。 |
| `firmware-scalara-hotspot-AndroidManifest.xml` | 固件解包（`app/ScalarAHotspot.apk`） | 相机端热点状态应用的解码清单。 |
| `smartremote-4.30-AndroidManifest.xml` | `analysis_430/ui/apk/AndroidManifest.xml` | 原版 4.30 APK 的解码清单。 |
| `smartremote-4.30-ui-report.md` | `analysis_430/ui/report_ui_430.md` | 最初的 UI/入口点报告；中文原文保留为 `smartremote-4.30-ui-report_zh.md`。 |
| `callgraph-detail.txt` | `analysis_430/callgraph/detail.txt` | 围绕 `SRCtrlRootState` 筛选的调用链。 |
| `callgraph-comparison.txt` | `analysis_430/callgraph/comparison.txt` | 原版与补丁版的规范化方法对比。 |
| `device-logs/l4-sta-capture.txt` `device-logs/l5-sta-capture.txt` `device-logs/l6-sta-capture.txt` `device-logs/l6-buf-dump.txt` | 相机端 logcat / 8099 内存日志抓取 | L 系列 STA 补丁运行的真机验证日志。 |
| `scripts/` | 来自 `analysis_430/` 的解析脚本 | 用于生成 DEX/清单/调用图证据的工具。 |

固件解包笔记与网络栈检查输出以 `firmware-a6000-3.21-ufu-analysis.txt` 和
`smartremote-4.30-netstack-inspect.txt` 的形式存放在本目录；反编译的参考应用
（`ScalarWebAPIDdService`、`ScalarAMarket`）位于 `../reference-apps/`。
L 系列补丁运行的真机验证抓取记录在
[`device-logs/`](device-logs/) 下（见 `../camera-patches/apmodes-test-matrix.md`）。
