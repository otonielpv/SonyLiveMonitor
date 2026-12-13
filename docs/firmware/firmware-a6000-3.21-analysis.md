# Sony a6000 (ILCE-6000) firmware 3.21 — reverse-engineering report

Chinese version: [`firmware-a6000-3.21-analysis_zh.md`](firmware-a6000-3.21-analysis_zh.md) · [Español](firmware-a6000-3.21-analysis_es.md)

> Scope: static analysis of the official firmware update file only. The source
> `.dat` was verified (SHA-256 identical before and after), no camera was
> connected, nothing was flashed, and no firmware file was modified.
> Evidence file: [`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt)
> (working notes). Methodology: [`firmware-analysis-methodology.md`](firmware-analysis-methodology.md).

Target: `FirmwareData_ILCE6000V321.dat`, 212,988,056 bytes,
SHA-256 `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f`.

## 1. Update container (.dat / UFU)

The update file is a UFU container starting with the 8-byte magic
`\x89UFU\r\n\x1a\n`, followed by chunks with a big-endian size and a 4-byte
type: `DATV`, `PROV`, `UDID`, `FDAT`, `DEND`.

- `FDAT` carries the encrypted firmware image.
- `DEND` holds a CRC-32 over the payload, which the parser verifies.

## 2. Decryption

`ufu_analysis/unpacked/config.yaml` from the unpack:

| Field | Value | Meaning |
|---|---|---|
| `dat.crypterName` | `CXD90014` | second-generation crypter = double AES-ECB (`constants.key_aes` + `key_cxd90014`) |
| `dat.isLens` | `false` | body firmware, not a lens |
| `fdat.model` | `0x41030035` | ILCE-6000 (matches `fwtool` `devices.yml`) |
| `fdat.region` | `0` | |
| `fdat.version` | `3.21` | |

After decryption, the FDAT header at offset 0 is `UDTRFIRM` + checksum +
`0100` — the expected magic/version, which proves the key selection was
correct.

## 3. Extracted layout

The unpack produces `firmware.fdat`, `firmware.tar`, `updater.img` (cramfs)
and `firmware.tar_unpacked/` (1.2 GB, 1388 files). The interesting partition
images live under `0700_part_image/dev/`:

| Image | Content |
|---|---|
| `nflasha3` | kernel: `vmlinux.bin`, `av-cam.bin`, initrd |
| `nflasha5` | raw partition, no container |
| `nflasha7` | Sony Linux rootfs / initrd tools: busybox, dnsmasq, iptables; empty `mnt/sdcard` |
| `nflasha15` | main Linux/RTOS rootfs (cramfs + squashfs): `wpa_supplicant`, `wpa_cli`, `orb-server`, `libNetService.so`, `libWlanAdjust.so`, `lib/netconf/*.conf` |
| `nflasha16` | Android 2.3.7 system partition ("ScalarA", board `diadem`) |

## 4. Android subsystem (nflasha16)

From `build.prop` and `etc/permissions/platform.xml`:

- Android 2.3.7, `ro.build.version.sdk=10`, model `ScalarA`, device `dslr-diadem`.
- `dalvik.vm.heapsize=24m`; anr traces at `/data/anr/traces.txt`.
- `init.rc` sets `EXTERNAL_STORAGE=/mnt/sdcard`, creates it `0000 system system`
  and symlinks `/sdcard`; the firmware tree contains **no** `vold.fstab` /
  `dev_mount` (storage is not managed by vold mounts).
- `platform.xml` maps `WRITE_EXTERNAL_STORAGE` to gid `sdcard_rw`, granted at
  install time on API 10 — which is why apps can write the SD card directly.

In-camera apps found in `app/`:

| APK | Package | Role |
|---|---|---|
| `SmartRemote.apk` (+`.odex`) | `com.sony.imaging.app.srctrl`, versionName **2.11** | the Smart Remote app the patch line replaces (the repo bundles and patches stock **4.30**; the network mechanism is identical) |
| `ScalarAHotspot.apk` | `com.sony.scalar.app.hotspot` | on-camera hotspot status UI (SSID/password display, WebView status). Display only — the group + DHCP are created by `wlan_tool`/`wpa_supplicant`/`dnsmasq` |
| `WifiSettings.apk` / `.odex` | | native Wi-Fi settings: `ApSearchListActivity$Scanner`, `ApManualSettingActivity`, `InputPasswordActivity`, `ConnectingActivity`, with `startScanActive`, `getScanResults`, `addNetwork`, `enableNetwork`, `reconnect` |
| `ScalarWebAPIDdService.apk` | | system SSDP/UPnP device-description responder (`urn:schemas-sony-com:service:ScalarWebAPI:1`, `X_ScalarWebAPI_ActionList_URL`); AIDL `com.sony.scalar.lib.webapiddservice.IDdService` |

## 5. Wi-Fi architecture — how the camera network actually works

`wlan_tool` (analyzed in [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt))
drives two interfaces of the same wireless stack:

- **`ath0`** — STA/BSS (client) interface.
- **`ath1`** — P2P interface.

### A. Wi-Fi Direct / P2P Group Owner (stock "DIRECT-xxxx" mode)

- `wlan_tool loadp2p` insmods `ar6000.ko targetconf=mobile` and starts both
  supplicants: `wpa_supplicant -Dnl80211 -i ath1 -c wpa_supplicant_p2p.conf`
  `-N -Dnl80211 -i ath0 -c wpa_supplicant.conf`.
- `lib/netconf/p2p.conf`: `p2p_go_intent=10` (always Group Owner),
  `max_num_sta=1`, `p2p_ssid_postfix=-WCM`, dynamic channel.
- DHCP is served by **dnsmasq on ath1**: server `192.168.122.1`, pool
  `192.168.122.100-200`, 86400 s lease — this is where the well-known
  `192.168.122.1` camera address comes from.
- SSID/PSK generation is native: `libWlanAdjust.so` exports
  `wlanGenerateFixedPsk32BHex` / `NsMiscGenerateFixedPsk32BHex`, `m_fixed_ssid`,
  `m_fixed_psk`, `WLAN_SET_FIXED_SSID/PSK`; SSID prefix literal `"DIRECT-"`,
  UUID derived from the MAC via `makeUUID_MAC_48` → `DIRECT-<postfix>:ILCE-6000`
  with a fixed 32-hex PSK.
- The SmartRemote odex drives the group through `com.sony.wifi.direct.DirectManager`
  (`startGroupOwner`, `removeGroup`, `getMySsid/setSsidPostfix`,
  `getStationList`, `handleStationConnected`).
- The JSON-RPC/web stack: `orb-server` (`WebApiLauncher.sh`, port 10000) plus
  the Android orb HTTP server on `http://192.168.122.1:8080` serving
  `/sony/camera` and `/sony/avContent`.

### B. Infrastructure / STA (camera as client of an existing AP)

- `wlan_tool load` (MODE_WLAN insmod, `devmode=sta`) + `wpa_supplicant` starts
  the STA side on `ath0` with `/data/misc/wifi/wpa_supplicant.conf`.
- `wlan_tool dhcpcd` runs `/system/bin/dhcpcd -B ath0` — the camera gets a
  normal DHCP lease **from the router**, not `192.168.122.1`.
- The firmware `etc/wifi/wpa_supplicant.conf` is a WPS enrollee profile
  (`ap_scan=1`, `update_config=1`, `wps_cred_processing=2`,
  `config_methods=physical_display virtual_push_button`).
- The firmware SmartRemote state machine contains the full WPS enrollee path
  (`NwWpsPbcState`, `NwWpsPinInputState`, `NwWpsRegisteringState`,
  `startWpsPbc`, `startWpsPin`, `handleProvisioningRequest`, ...) — the camera
  can join an existing AP via WPS PBC/PIN as a normal station.
- Once joined, the address is the router lease; discovery is SSDP-based:
  `ScalarWebAPIDdService` publishes `X_ScalarWebAPI_ActionList_URL` in its
  device description (`share/network/dlna/ScalarWebApiDesc.xml`) — exactly what
  SonyLiveMonitor's SSDP discovery consumes.

## 6. Conclusions used by the patch line

1. **One wireless stack, two roles.** STA and P2P are modes of the same
   `wpa_supplicant` + `wlan_tool` system, not separate hardware paths. A
   camera-side app does not need to reimplement scanning or joining —
   `WifiSettings.odex` (and the system auto-reconnect to a saved profile)
   already do that; the app only needs to (a) not tear the connection down on
   start and (b) start its SSDP/WebAPI services on the STA interface.
2. **The stock 4.30 app force-restarts Wi-Fi** on launch and auto-creates a
   P2P GO (see [`../camera-patches/smartremote-4.30-ui-analysis.md`](../camera-patches/smartremote-4.30-ui-analysis.md)),
   which is why the dual-mode patch intercepts `onResume`, `handleWifiStateChanged`,
   `handleDirectStateChanged` and friends.
3. **After joining, DHCP comes from the router**, so the legacy
   `192.168.122.1` host advertised in the description XML must be rewritten on
   the phone side (`CameraHostRewriter`, see
   [`../app/ap-infrastructure-mode.md`](../app/ap-infrastructure-mode.md)).
4. **WPS credentials persist** (`update_config=1`), which is why the practical
   usage is: join the router once in the camera Wi-Fi settings, then launch the
   patched app and choose STA — the system reconnects to the saved profile.

## 7. Evidence index

| Artifact | Where |
|---|---|
| Unpack working notes | [`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt) |
| Firmware config (model/crypter) | [`../evidence/firmware-config.yaml`](../evidence/firmware-config.yaml) |
| `wlan_tool` embedded script | [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt) |
| Firmware SmartRemote 2.11 manifest | [`../evidence/firmware-smartremote-2.11-AndroidManifest.xml`](../evidence/firmware-smartremote-2.11-AndroidManifest.xml) |
| ScalarAHotspot manifest | [`../evidence/firmware-scalara-hotspot-AndroidManifest.xml`](../evidence/firmware-scalara-hotspot-AndroidManifest.xml) |
| Wi-Fi settings review (join-AP capability) | [`firmware-wifi-settings-review.md`](firmware-wifi-settings-review.md) |
| Firmware 2.11 / APK 4.30 cross-comparison | [`../camera-patches/smartremote-4.30-ap-mode-analysis.md`](../camera-patches/smartremote-4.30-ap-mode-analysis.md) |
| System DD service reference decompilation | [`../reference-apps/`](../reference-apps/) |

The 213 MB firmware payload, decrypted images and 1.2 GB unpack tree stay
outside the repository and can be regenerated with the documented commands
(see the methodology).
