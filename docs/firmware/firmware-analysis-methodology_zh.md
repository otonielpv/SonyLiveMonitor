# 固件分析方法论

English version: [firmware-analysis-methodology.md](firmware-analysis-methodology.md) · [Español](firmware-analysis-methodology_es.md)

a6000 固件 3.21 与 Smart Remote 4.30 APK 的分析方式，旨在使工作可复现。报告本身为
[`firmware-a6000-3.21-analysis_zh.md`](firmware-a6000-3.21-analysis_zh.md)；4.30
APK 工作流遵循相同的证据纪律。

## 0. 安全规则（不可协商）

1. **只读目标。** 用 `sha256sum` 在前后对固件文件计算哈希，并要求两值一致。静态分析期间不连接相机、不刷机、不以写入方式打开固件文件。
2. **仅使用公开工具**，并以 commit 固定版本：[Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)
   （`pmca/firmware/__init__.py` 定位 `.dat`/FDAT 分块）和
   [fwtool.py](https://github.com/ma1co/fwtool.py)（实际的解密器与解包器）。
3. **每条结论都有等级**（见 §4）。区分「字节证明了 X」与「我预期硬件会做 X」。

## 1. 工具链

所有工具位于 `D:/Project/SonyCamera/_tools`（Windows、Git Bash）：

| 工具 | 路径 / 版本 | 用途 |
|---|---|---|
| JDK | `_tools/jdk/jdk-17.0.16+8` | 补丁签名的 `javac`/`keytool`（`SignV1.java`）|
| Android build-tools | `_tools/android-sdk/build-tools/36.0.0` | `zipalign`、`dexdump`、`apksigner` |
| apktool | `_tools/apktool/apktool.jar` 2.9.3 | 解码/重构建 APK、baksmali |
| Python 3 | 系统 | 全部解析/验证脚本 |
| fwtool.py / PMCA-RE | 克隆到 `ufu_analysis/` | 固件解密 + 解包 |

通过本地代理克隆（如需要）：
`git -c http.proxy=http://127.0.0.1:7890 clone --depth 1 <repo> <dir>`。

## 2. 固件解包流程

```bash
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # before
python ufu_analysis/fwtool.py/fwtool.py unpack \
  -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # after — must match
```

解包树的阅读顺序：

1. `config.yaml` —— 机型 / 区域 / 版本 / 加密器名称（在你信任任何载荷之前，先说明适用哪种解密方案）。
2. `firmware.tar_unpacked/0700_part_image/dev/` —— 分区镜像
   （`nflasha3` 内核、`nflasha7` Linux 工具、`nflasha15` Linux/RTOS 根文件系统、
   `nflasha16` Android 系统）。Cramfs/squashfs 镜像以只读方式挂载或解包；
   `nflasha16` 是包含 Android 应用的那个。
3. 在 `nflasha16` 内部：`app/*.apk(.odex)` 为应用层，
   `build.prop`、`init.rc`、`etc/permissions/platform.xml`、`etc/wifi/*.conf`
   为平台事实依据。

## 3. Android 层分析

- **清单文件**：用 apktool 或纯 Python 解析器
  [`../evidence/scripts/axml.py`](../evidence/scripts/axml.py) 解码 —— 无需 Java。
- **DEX / odex**：用 apktool 经 baksmali 得到 smali；对于快速问题
  （「符号 X 在任何地方被调用过吗？」），纯 Python 的 DEX 遍历器
  [`../evidence/scripts/dexparse.py`](../evidence/scripts/dexparse.py) /
  [`inspect_dex.py`](../evidence/scripts/inspect_dex.py) 可在数秒内扫描整个 DEX
  的字符串/方法引用。
- **调用图**：`q_disasm.py` 生成方法边转储
  （`original_edges.txt`、`patched_edges.txt`）；归一化比较
  （`compare.py`）确切显示补丁新增或删除了哪些链 ——
  见 [`../evidence/callgraph-comparison.txt`](../evidence/callgraph-comparison.txt)。
- **反优化后的参考实现**：值得作为参考实现阅读的系统应用
  （如 `ScalarWebAPIDdService`、`ScalarAMarket`）已反编译保留在
  [`../reference-apps/`](../reference-apps/) 下。
- **证据副本**：紧凑、可入仓的摘录（配置、清单、
  内嵌脚本、选定的调用链）放入 [`../evidence/`](../evidence/) 并附 README 表；
  多 GB 的树保留在仓库之外，按上述命令重新生成。

## 4. 证据等级

| 等级 | 含义 | 允许的表述 |
|---|---|---|
| **L1 直接静态实证** | 字节/指令/清单/哈希层面，可独立复算 | 「字节码证明该调用存在」|
| **L2 静态派生结论** | L1 + 平台语义 / 状态机推理 | 「该调用链会触发」|
| **L3 跨版本对照** | 固件 2.11 vs APK 4.30 vs 手机端源码 | 「固件侧曾经有此能力」|
| **L4 设计建议** | 已提出，但未实测 | 「待验证」|

报告必须注明每条结论的等级，并明确列出未验证的边界
（所用风格见 ap 模式分析报告）。

## 5. 真机验证通道（a6000 特殊性）

原厂相机**默认没有 ADB 也没有 root**；固件为 Android
2.3.7（API 10），运行在老旧的 dalvik 上。本项目总结的后果：

- 业务日志无法可靠地写入 logcat 或文件 —— 可行通道是
  应用内通过 HTTP 8099 端口提供的**内存环形缓冲区**
  （仿 OpenMemories-Tweak 的 StringBuffer Logger）。本相机上四条尝试过的文件记录路径均静默失败。
- 取回方式：在应用存活期间，从同网 PC 执行 `curl http://<camera-ip>:8099/`。相机重启会销毁该缓冲区。
- 老旧 dalvik 在 dexopt 时拒绝 `static synchronized` 方法
  （`INSTALL_FAILED_DEXOPT`）；手写 smali 还须遵守
  有符号 16 位 `const/16` 边界与 int/ref 寄存器类型 —— **寄存器索引扫描无法捕获类型混淆；只有真机 dexopt（或完整的类型流检查）能捕获它**。每个假设只安排一次安装尝试；经重定向 USB 安装约需
  ~100–130 秒。
- 向相机安装 APK 使用 `adb install <apk>`（启用时走网络 adb）
  或 PMCA-RE；签名不同时通过相机的应用管理卸载。

## 6. 复现 4.30 APK 分析

```bash
# decode the stock APK (raw resources; only classes.dex is rebuilt later)
java -jar _tools/apktool/apktool.jar d -r -f -o analysis_430/ui/apk \
  camera-patches/SmartRemote-a6000-original-v4.30.apk

# symbol-level scans
python docs/evidence/scripts/inspect_dex.py <unpacked>/classes.dex > analysis_430/netstack/inspect_dex.out

# call-graph + comparison
python docs/evidence/scripts/q_disasm.py <unpacked> ...
python docs/evidence/scripts/compare.py analysis_430/callgraph
```

报告中引用的参考 APK：
`camera-patches/SmartRemote-a6000-original-v4.30.apk`（原厂）、
`camera-patches/SonyLiveMonitor-a6000-avcontent.apk`（avContent 基底）、
`camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`（当前补丁构建）。
