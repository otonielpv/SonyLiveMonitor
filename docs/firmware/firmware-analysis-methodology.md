# Firmware analysis methodology

Chinese version: [`firmware-analysis-methodology_zh.md`](firmware-analysis-methodology_zh.md) · [Español](firmware-analysis-methodology_es.md)

How the a6000 firmware 3.21 and the Smart Remote 4.30 APK were analyzed, so the
work is reproducible. The report itself is
[`firmware-a6000-3.21-analysis.md`](firmware-a6000-3.21-analysis.md); the 4.30
APK workflow shares the same evidence discipline.

## 0. Safety rules (non-negotiable)

1. **Read-only target.** Hash the firmware file before and after with
   `sha256sum` and require the two values to be identical. No camera is
   connected during static analysis, nothing is flashed, no firmware file is
   opened for writing.
2. **Public tools only**, pinned by commit: [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)
   (`pmca/firmware/__init__.py` locates the `.dat`/FDAT chunk) and
   [fwtool.py](https://github.com/ma1co/fwtool.py) (the actual decryptor and
   unpacker).
3. **Every claim gets a level** (see §4). Separate "the bytes prove X" from "I
   expect the hardware to do X".

## 1. Toolchain

All tools live under `D:/Project/SonyCamera/_tools` (Windows, Git Bash):

| Tool | Path / version | Use |
|---|---|---|
| JDK | `_tools/jdk/jdk-17.0.16+8` | `javac`/`keytool` for patch signing (`SignV1.java`) |
| Android build-tools | `_tools/android-sdk/build-tools/36.0.0` | `zipalign`, `dexdump`, `apksigner` |
| apktool | `_tools/apktool/apktool.jar` 2.9.3 | decode/rebuild APK, baksmali |
| Python 3 | system | all parsing/verification scripts |
| fwtool.py / PMCA-RE | cloned into `ufu_analysis/` | firmware decrypt + unpack |

Cloning through a local proxy (if needed):
`git -c http.proxy=http://127.0.0.1:7890 clone --depth 1 <repo> <dir>`.

## 2. Firmware unpack procedure

```bash
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # before
python ufu_analysis/fwtool.py/fwtool.py unpack \
  -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # after — must match
```

Reading order of the unpacked tree:

1. `config.yaml` — model / region / version / crypter name (tells you which
   decryption scheme applies before you trust any payload).
2. `firmware.tar_unpacked/0700_part_image/dev/` — partition images
   (`nflasha3` kernel, `nflasha7` Linux tools, `nflasha15` Linux/RTOS rootfs,
   `nflasha16` Android system). Cramfs/squashfs images are mounted or unpacked
   read-only; `nflasha16` is the one containing the Android apps.
3. Inside `nflasha16`: `app/*.apk(.odex)` for the app layer,
   `build.prop`, `init.rc`, `etc/permissions/platform.xml`, `etc/wifi/*.conf`
   for the platform facts.

## 3. Analyzing the Android layer

- **Manifests**: decode with apktool or the pure-Python parser
  [`../evidence/scripts/axml.py`](../evidence/scripts/axml.py) — no Java needed.
- **DEX / odex**: baksmali via apktool for smali; for quick questions
  (`is symbol X called anywhere?`) the pure-Python DEX walkers
  [`../evidence/scripts/dexparse.py`](../evidence/scripts/dexparse.py) /
  [`inspect_dex.py`](../evidence/scripts/inspect_dex.py) scan the whole DEX
  for string/method refs in seconds.
- **Call graphs**: `q_disasm.py` produces method-edge dumps
  (`original_edges.txt`, `patched_edges.txt`); normalized comparisons
  (`compare.py`) show exactly which chains the patch added or removed —
  see [`../evidence/callgraph-comparison.txt`](../evidence/callgraph-comparison.txt).
- **Deodexed references**: system apps worth reading as reference
  implementations (e.g. `ScalarWebAPIDdService`, `ScalarAMarket`) are kept
  decompiled under [`../reference-apps/`](../reference-apps/).
- **Evidence copies**: compact, repo-safe extracts (config, manifests,
  embedded scripts, selected call chains) go to [`../evidence/`](../evidence/)
  with a README table; the multi-GB trees stay outside the repository and are
  regenerated from the commands above.

## 4. Evidence levels

| Level | Meaning | Allowed wording |
|---|---|---|
| **L1** direct static evidence | byte/instruction/manifest/hash level, independently recomputable | "bytecode proves the call exists" |
| **L2** static derived conclusion | L1 + platform semantics / state-machine reasoning | "this call chain will trigger" |
| **L3** cross-version comparison | firmware 2.11 vs APK 4.30 vs phone source | "the firmware side once had this" |
| **L4** design suggestion | proposed, not measured | "to be verified" |

Reports must state the level per claim and list unverified boundaries
explicitly (see the ap-mode analysis report for the applied style).

## 5. On-device verification channel (a6000 specifics)

The stock camera has **no ADB by default and no root**; firmware is Android
2.3.7 (API 10) on old dalvik. Consequences learned on this project:

- Business logs cannot go to logcat or files reliably — the working channel is
  an **in-memory ring buffer served over HTTP on port 8099** inside the app
  (modeled after OpenMemories-Tweak's StringBuffer Logger). File logging
  failed silently on all four attempted paths on this camera.
- Retrieval: `curl http://<camera-ip>:8099/` from a PC on the same network,
  while the app is alive. A camera reboot destroys the buffer.
- Old dalvik rejects `static synchronized` methods at dexopt
  (`INSTALL_FAILED_DEXOPT`); smali written by hand must also respect
  signed-16-bit `const/16` bounds and int/ref register typing — **register-index
  scans cannot catch type confusion; only on-device dexopt (or a full type-flow
  check) catches it**. Budget one install attempt per hypothesis; installs take
  ~100–130 s over redirected USB.
- APK installation to the camera is done with `adb install <apk>` (network adb
  when enabled) or PMCA-RE; uninstall via the camera's Application Management
  when signatures differ.

## 6. Reproducing the 4.30 APK analysis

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

Reference APKs referenced by the reports:
`camera-patches/SmartRemote-a6000-original-v4.30.apk` (stock),
`camera-patches/SonyLiveMonitor-a6000-avcontent.apk` (avContent base),
`camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` (current patch build).
