# Revisión de la configuración Wi-Fi del firmware a6000 3.21

[English](firmware-wifi-settings-review.md) · [中文](firmware-wifi-settings-review_zh.md)

Raíz de evidencias del firmware utilizada para esta revisión:

`D:/Project/SonyCamera/ufu_analysis/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha16_unpacked_unpacked/`

- **La cámara puede unirse a un AP normal.** `app/WifiSettings.odex` contiene `ApSearchListActivity$Scanner`, `ApManualSettingActivity`, `InputPasswordActivity`, `ConnectingActivity` y los métodos `startScanActive`, `getScanResults`, `addNetwork`, `enableNetwork` y `reconnect`. `app/WifiSettings.apk` contiene diseños para la búsqueda de AP, la configuración manual y la introducción de contraseñas. Esta es evidencia estática de que los ajustes del sistema pueden configurar y conectar un AP; la app de la cámara no necesita reimplementar el escaneo ni la introducción del SSID. La entrada en el menú y la compatibilidad no se verificaron en hardware.
- **Base a nivel de sistema.** `bin/wlan_tool:12-14,34,97-110,215-233` usa `ath0` para STA/BSS y `ath1` para P2P, y carga ambas interfaces juntas. Las líneas `366-400` ejecutan `/system/bin/dhcpcd -B` por interfaz y leen `/data/misc/wifi/wpa_supplicant.conf` y `wpa_supplicant_p2p.conf` a través del mismo supplicant. `etc/wifi/wpa_supplicant.conf:1-5` es un archivo de configuración del firmware que contiene `update_config=1` y `ap_scan=1`; por sí solo no demuestra cómo se genera el archivo en tiempo de ejecución.
- **Límite.** Las interfaces duales y una pila inalámbrica del sistema compartida respaldan la idea de reutilizar una conexión existente, pero no prueban que la conexión sobreviva al inicio de Smart Remote. `bin/wlan_tool:270-284` muestra que descargar el controlador afecta a la conectividad. Si la conexión se pierde debe determinarse mediante el análisis de la máquina de estados del APK y pruebas en hardware.
