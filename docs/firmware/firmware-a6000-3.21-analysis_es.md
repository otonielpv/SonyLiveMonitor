# Sony a6000 (ILCE-6000) firmware 3.21 — informe de ingeniería inversa

[English](firmware-a6000-3.21-analysis.md) · [中文](firmware-a6000-3.21-analysis_zh.md)

> Alcance: análisis estático únicamente del archivo oficial de actualización de firmware. El archivo fuente `.dat` se verificó (SHA-256 idéntico antes y después), no se conectó ninguna cámara, no se flasheó nada y no se modificó ningún archivo de firmware.
> Archivo de evidencia: [`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt)
> (notas de trabajo). Metodología: [`firmware-analysis-methodology_es.md`](firmware-analysis-methodology_es.md).

Objetivo: `FirmwareData_ILCE6000V321.dat`, 212,988,056 bytes,
SHA-256 `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f`.

## 1. Contenedor de actualización (.dat / UFU)

El archivo de actualización es un contenedor UFU que comienza con la magia de 8 bytes
`\x89UFU\r\n\x1a\n`, seguida de bloques con un tamaño en big-endian y un tipo de 4 bytes: `DATV`, `PROV`, `UDID`, `FDAT`, `DEND`.

- `FDAT` transporta la imagen de firmware cifrada.
- `DEND` contiene un CRC-32 sobre el payload, que el parser verifica.

## 2. Descifrado

`ufu_analysis/unpacked/config.yaml` del desempaquetado:

| Campo | Valor | Significado |
|---|---|---|
| `dat.crypterName` | `CXD90014` | cifrador de segunda generación = AES-ECB doble (`constants.key_aes` + `key_cxd90014`) |
| `dat.isLens` | `false` | firmware del cuerpo, no de un objetivo |
| `fdat.model` | `0x41030035` | ILCE-6000 (coincide con `devices.yml` de `fwtool`) |
| `fdat.region` | `0` | |
| `fdat.version` | `3.21` | |

Tras el descifrado, la cabecera FDAT en el offset 0 es `UDTRFIRM` + checksum +
`0100` — la magia/versión esperada, lo que prueba que la selección de clave fue correcta.

## 3. Layout extraído

El desempaquetado produce `firmware.fdat`, `firmware.tar`, `updater.img` (cramfs)
y `firmware.tar_unpacked/` (1.2 GB, 1388 archivos). Las imágenes de partición interesantes viven bajo `0700_part_image/dev/`:

| Imagen | Contenido |
|---|---|
| `nflasha3` | kernel: `vmlinux.bin`, `av-cam.bin`, initrd |
| `nflasha5` | partición cruda, sin contenedor |
| `nflasha7` | rootfs Linux de Sony / herramientas de initrd: busybox, dnsmasq, iptables; `mnt/sdcard` vacío |
| `nflasha15` | rootfs principal Linux/RTOS (cramfs + squashfs): `wpa_supplicant`, `wpa_cli`, `orb-server`, `libNetService.so`, `libWlanAdjust.so`, `lib/netconf/*.conf` |
| `nflasha16` | partición del sistema Android 2.3.7 ("ScalarA", placa `diadem`) |

## 4. Subsistema Android (nflasha16)

De `build.prop` y `etc/permissions/platform.xml`:

- Android 2.3.7, `ro.build.version.sdk=10`, modelo `ScalarA`, dispositivo `dslr-diadem`.
- `dalvik.vm.heapsize=24m`; trazas ANR en `/data/anr/traces.txt`.
- `init.rc` establece `EXTERNAL_STORAGE=/mnt/sdcard`, lo crea como `0000 system system`
  y enlaza `/sdcard`; el árbol de firmware **no** contiene `vold.fstab` /
  `dev_mount` (el almacenamiento no se gestiona mediante montajes de vold).
- `platform.xml` mapea `WRITE_EXTERNAL_STORAGE` al gid `sdcard_rw`, concedido
  en tiempo de instalación en API 10 — por eso las apps pueden escribir directamente en la tarjeta SD.

Apps en la cámara encontradas en `app/`:

| APK | Paquete | Función |
|---|---|---|
| `SmartRemote.apk` (+`.odex`) | `com.sony.imaging.app.srctrl`, versionName **2.11** | la app Smart Remote que reemplaza la línea de parches (el repositorio incluye y parchea el stock **4.30**; el mecanismo de red es idéntico) |
| `ScalarAHotspot.apk` | `com.sony.scalar.app.hotspot` | UI de estado del hotspot en la cámara (visualización de SSID/contraseña, estado WebView). Solo visualización — el grupo + DHCP los crean `wlan_tool`/`wpa_supplicant`/`dnsmasq` |
| `WifiSettings.apk` / `.odex` | | ajustes Wi-Fi nativos: `ApSearchListActivity$Scanner`, `ApManualSettingActivity`, `InputPasswordActivity`, `ConnectingActivity`, con `startScanActive`, `getScanResults`, `addNetwork`, `enableNetwork`, `reconnect` |
| `ScalarWebAPIDdService.apk` | | respondedor de descripción de dispositivo SSDP/UPnP del sistema (`urn:schemas-sony-com:service:ScalarWebAPI:1`, `X_ScalarWebAPI_ActionList_URL`); AIDL `com.sony.scalar.lib.webapiddservice.IDdService` |

## 5. Arquitectura Wi-Fi — cómo funciona realmente la red de la cámara

`wlan_tool` (analizado en [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt))
controla dos interfaces de la misma pila inalámbrica:

- **`ath0`** — interfaz STA/BSS (cliente).
- **`ath1`** — interfaz P2P.

### A. Wi-Fi Direct / P2P Group Owner (modo stock "DIRECT-xxxx")

- `wlan_tool loadp2p` inserta con insmod `ar6000.ko targetconf=mobile` y arranca ambos
  supplicants: `wpa_supplicant -Dnl80211 -i ath1 -c wpa_supplicant_p2p.conf`
  `-N -Dnl80211 -i ath0 -c wpa_supplicant.conf`.
- `lib/netconf/p2p.conf`: `p2p_go_intent=10` (siempre Group Owner),
  `max_num_sta=1`, `p2p_ssid_postfix=-WCM`, canal dinámico.
- El DHCP lo sirve **dnsmasq en ath1**: servidor `192.168.122.1`, pool
  `192.168.122.100-200`, arrendamiento de 86400 s — de ahí proviene la conocida
  dirección de la cámara `192.168.122.1`.
- La generación de SSID/PSK es nativa: `libWlanAdjust.so` exporta
  `wlanGenerateFixedPsk32BHex` / `NsMiscGenerateFixedPsk32BHex`, `m_fixed_ssid`,
  `m_fixed_psk`, `WLAN_SET_FIXED_SSID/PSK`; prefijo literal del SSID `"DIRECT-"`,
  UUID derivado de la MAC mediante `makeUUID_MAC_48` → `DIRECT-<postfix>:ILCE-6000`
  con un PSK fijo de 32 hexadecimales.
- El odex de SmartRemote controla el grupo mediante `com.sony.wifi.direct.DirectManager`
  (`startGroupOwner`, `removeGroup`, `getMySsid/setSsidPostfix`,
  `getStationList`, `handleStationConnected`).
- La pila JSON-RPC/Web: `orb-server` (`WebApiLauncher.sh`, puerto 10000) más
  el servidor HTTP orb de Android en `http://192.168.122.1:8080` que sirve
  `/sony/camera` y `/sony/avContent`.

### B. Infraestructura / STA (la cámara como cliente de un AP existente)

- `wlan_tool load` (insmod MODE_WLAN, `devmode=sta`) + `wpa_supplicant` arranca el lado STA en `ath0`
  con `/data/misc/wifi/wpa_supplicant.conf`.
- `wlan_tool dhcpcd` ejecuta `/system/bin/dhcpcd -B ath0` — la cámara obtiene un arrendamiento DHCP normal **del router**, no `192.168.122.1`.
- El `etc/wifi/wpa_supplicant.conf` del firmware es un perfil de enrollee WPS
  (`ap_scan=1`, `update_config=1`, `wps_cred_processing=2`,
  `config_methods=physical_display virtual_push_button`).
- La máquina de estados SmartRemote del firmware contiene la ruta completa de enrollee WPS
  (`NwWpsPbcState`, `NwWpsPinInputState`, `NwWpsRegisteringState`,
  `startWpsPbc`, `startWpsPin`, `handleProvisioningRequest`, ...) — la cámara
  puede unirse a un AP existente mediante WPS PBC/PIN como estación normal.
- Una vez unida, la dirección es el arrendamiento del router; el descubrimiento es basado en SSDP:
  `ScalarWebAPIDdService` publica `X_ScalarWebAPI_ActionList_URL` en su
  descripción de dispositivo (`share/network/dlna/ScalarWebApiDesc.xml`) — exactamente lo que
  consume el descubrimiento SSDP de SonyLiveMonitor.

## 6. Conclusiones usadas por la línea de parches

1. **Una sola pila inalámbrica, dos roles.** STA y P2P son modos del mismo
   sistema `wpa_supplicant` + `wlan_tool`, no rutas de hardware separadas. Una app
   del lado de la cámara no necesita reimplementar el escaneo ni la unión —
   `WifiSettings.odex` (y la reconexión automática del sistema a un perfil guardado)
   ya lo hacen; la app solo necesita (a) no desmontar la conexión al arrancar y
   (b) arrancar sus servicios SSDP/WebAPI en la interfaz STA.
2. **La app stock 4.30 fuerza el reinicio de Wi-Fi** al arrancar y crea automáticamente
   un P2P GO (ver [`../camera-patches/smartremote-4.30-ui-analysis.md`](../camera-patches/smartremote-4.30-ui-analysis.md)),
   por lo que el parche de doble modo intercepta `onResume`, `handleWifiStateChanged`,
   `handleDirectStateChanged` y similares.
3. **Tras unirse, el DHCP proviene del router**, así que la dirección host heredada
   `192.168.122.1` anunciada en el XML de descripción debe reescribirse en el
   lado del teléfono (`CameraHostRewriter`, ver
   [`../app/ap-infrastructure-mode.md`](../app/ap-infrastructure-mode.md)).
4. **Las credenciales WPS persisten** (`update_config=1`), por lo que el uso práctico
   es: unirse al router una vez en los ajustes Wi-Fi de la cámara y luego lanzar la
   app parcheada y elegir STA — el sistema reconecta al perfil guardado.

## 7. Índice de evidencias

| Artefacto | Dónde |
|---|---|
| Notas de trabajo del desempaquetado | [`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt) |
| Configuración del firmware (modelo/cifrador) | [`../evidence/firmware-config.yaml`](../evidence/firmware-config.yaml) |
| Script embebido de `wlan_tool` | [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt) |
| Manifest de SmartRemote 2.11 del firmware | [`../evidence/firmware-smartremote-2.11-AndroidManifest.xml`](../evidence/firmware-smartremote-2.11-AndroidManifest.xml) |
| Manifest de ScalarAHotspot | [`../evidence/firmware-scalara-hotspot-AndroidManifest.xml`](../evidence/firmware-scalara-hotspot-AndroidManifest.xml) |
| Revisión de ajustes Wi-Fi (capacidad de unirse a AP) | [`firmware-wifi-settings-review_es.md`](firmware-wifi-settings-review_es.md) |
| Comparación firmware 2.11 / APK 4.30 | [`../camera-patches/smartremote-4.30-ap-mode-analysis.md`](../camera-patches/smartremote-4.30-ap-mode-analysis.md) |
| Descompilación de referencia del servicio DD del sistema | [`../reference-apps/`](../reference-apps/) |

El payload de firmware de 213 MB, las imágenes descifradas y el árbol desempaquetado de 1.2 GB quedan fuera del repositorio y pueden regenerarse con los comandos documentados (ver la metodología).
