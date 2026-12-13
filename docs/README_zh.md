# 文档索引

English version: [README.md](README.md) · 本文件 · [Español](README_es.md)

所有持续维护的文档均有英文（基础文件名）、中文（`_zh`）和西班牙语（`_es`）三种版本，文件名除后缀外完全相同。原始证据文件、脚本与反编译产物保留原始语言，不做翻译。

从这里开始：

- 安装相机补丁 + 手机应用 → [快速上手](#getting-started)
- 应用能做什么 → [应用功能](#app-features)
- 相机端补丁如何工作 → [相机补丁（SmartRemote 4.30）](#camera-patch-smartremote-430)
- 固件是如何被逆向的 → [固件分析](#firmware-analysis)

<a id="getting-started"></a>

## 快速上手

| 文档 | 内容 |
|---|---|
| [`getting-started/installer-guide.md`](getting-started/installer-guide.md) | 一键式桌面安装器：无需任何命令行即可为相机打补丁。 |
| [`getting-started/a6000-live-monitor-guide.md`](getting-started/a6000-live-monitor-guide.md) | 完整手册：每一步的手动操作、故障排查，以及出问题时的参考。 |

<a id="app-features"></a>

## 应用功能

| 文档 | 内容 |
|---|---|
| [`app/live-monitor-app.md`](app/live-monitor-app.md) | 整合版应用：STA 适配的应用 + avContent、音量键快门、相机式界面、HUD 曝光行。 |
| [`app/android-camera-style-ui.md`](app/android-camera-style-ui.md) | Android 相机式界面：布局参考、图标来源、行为细节。 |
| [`app/volume-shutter.md`](app/volume-shutter.md) | 音量键快门的设计与测试。 |
| [`app/ap-infrastructure-mode.md`](app/ap-infrastructure-mode.md) | 手机侧 STA/基础设施模式支持：`CameraHostRewriter` 以及相机接入路由器（而非自带热点）时的主机改写。 |

<a id="camera-patch-smartremote-430"></a>

## 相机补丁（SmartRemote 4.30）

构建产物位于 [`camera-patches/`](../camera-patches/)；当前经真机验证的构建是 `SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`。

| 文档 | 内容 |
|---|---|
| [`camera-patches/smartremote-4.30-ap-mode-analysis.md`](camera-patches/smartremote-4.30-ap-mode-analysis.md) | 实现前静态分析：为什么原版 4.30 无法保持已有连接（证据分级、哈希、调用链）。 |
| [`camera-patches/smartremote-4.30-ap-mode-implementation.md`](camera-patches/smartremote-4.30-ap-mode-implementation.md) | 已实现的双模式补丁：对话框、STA_KEEP/P2P 分支、构建 + 验证流水线。 |
| [`camera-patches/smartremote-4.30-ui-analysis.md`](camera-patches/smartremote-4.30-ui-analysis.md) | 4.30 UI/入口点分析：启动时重启 Wi-Fi 并自动创建 GO。 |
| [`camera-patches/apmodes-test-matrix.md`](camera-patches/apmodes-test-matrix.md) | 每个补丁版本（A…L7）的测试矩阵与真机结论；L7 是经真机验证可用的构建。 |
| [`camera-patches/slog-diagnostic-notes.md`](camera-patches/slog-diagnostic-notes.md) | SLog 埋点说明：日志通道、心跳、崩溃捕获。 |

<a id="firmware-analysis"></a>

## 固件分析

| 文档 | 内容 |
|---|---|
| [`firmware/firmware-a6000-3.21-analysis.md`](firmware/firmware-a6000-3.21-analysis.md) | 固件 3.21 报告：UFU 容器、解密、分区布局、Android 2.3.7 子系统、Wi-Fi/P2P/STA 架构。 |
| [`firmware/firmware-analysis-methodology.md`](firmware/firmware-analysis-methodology.md) | 可复现的方法论：只读规则、工具、解包流程、DEX 分析、证据分级、设备端日志通道。 |
| [`firmware/firmware-wifi-settings-review.md`](firmware/firmware-wifi-settings-review.md) | Wi-Fi 设置审查：相机原生加入普通 AP 的能力。 |

## 证据（不翻译）

[`evidence/README.md`](evidence/README.md) 收录了适合放入仓库的精简证据：固件配置与清单、内嵌的 `wlan_tool` 脚本、调用图摘录、解析脚本以及 [真机抓取日志](evidence/device-logs/)（L4/L6 STA 真机验证）。

## 参考应用

[`reference-apps/`](reference-apps/) 存放用作参考实现的反编译系统应用：`ScalarWebAPIDdService`（系统 SSDP 设备描述服务，`IDdService` AIDL）和 `ScalarAMarket`。

## 交接归档（历史记录，中文）

STA 重启调试会话（L4 状态）的时间点记录，按原样保留作为历史：

- [`handoff/STATUS_AND_PROBLEM.md`](handoff/STATUS_AND_PROBLEM.md) — 状态、重启证据、假设、约束。
- [`handoff/PROMPT_FOR_AI.md`](handoff/PROMPT_FOR_AI.md) — 交接简报。
- [`handoff/smali_ref/`](handoff/smali_ref/) — 参考 smali（`SRCtrlRootState`、`SsdpDevice`、`ServerConf`、`SsdpDeviceJni`）；权威补丁逻辑是 `camera-patches/build_ap_modes.py`。

## 设计参考与图标

- [`design-references/`](design-references/README.md) — 用作布局参考的手机相机 UI 截图（不随应用打包）。
- [`icons/`](icons/README.md) — 用户提供的 SVG 图标，转换为 VectorDrawable。

## 发布说明

[`RELEASE_NOTES.md`](RELEASE_NOTES.md) — 各版本变更与下载列表。
