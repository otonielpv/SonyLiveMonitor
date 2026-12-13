# Informe de análisis AP/STA de Smart Remote 4.30

[English](smartremote-4.30-ap-mode-analysis.md) · [中文](smartremote-4.30-ap-mode-analysis_zh.md)

> Alcance: solo análisis estático, usando la salida local del desempaquetado del firmware, dos APKs de cámara, la salida de inspección de DEX/binarios y código fuente del lado del teléfono. No se conectó ninguna cámara, no se flasheó firmware y no se modificó código fuente durante el análisis original.
> Propósito: preservar las conclusiones, la evidencia y los límites no verificados sobre si la versión 4.30 puede seguir usando un AP de terceros (red STA/infraestructura).
> Estado actual: esta es la investigación previa a la implementación. Véase [`smartremote-4.30-ap-mode-implementation.md`](smartremote-4.30-ap-mode-implementation.md) para el parche de modo dual ya implementado.

## 0. Niveles de evidencia y artefactos primarios

### 0.1 Niveles de evidencia

| Nivel | Significado | Formulación permitida |
|---|---|---|
| **L1 evidencia estática directa** | Se puede recomputar de forma independiente, sin supuestos de ejecución, a nivel de byte/instrucción, manifiesto, `config.yaml`, hash de archivo o diff elemento por elemento | «El bytecode prueba que la llamada existe / no existe»; «el valor del archivo es X» |
| **L2 conclusión estática derivada** | Evidencia L1 más semántica de la plataforma Android/Java o razonamiento explícito de máquina de estados; sin logcat de hardware ni captura de paquetes | «Esta cadena de llamadas se activará / se desmontará»; «estáticamente no puede conservarse» |
| **L3 comparación entre versiones / entre artefactos** | Comparación de artefactos de versiones distintas, como firmware 2.11, APK 4.30 y código fuente del teléfono | «El lado del firmware tuvo esta capacidad; el APK 4.30 no tiene la ruta correspondiente» |
| **L4 sugerencia de diseño / inferencia no verificada** | Cambio propuesto o comportamiento de hardware esperado, no implementado ni medido | «Hay que añadir / se sugiere / por verificar» |

### 0.2 Archivos de evidencia primarios

| Tipo | Ruta |
|---|---|
| Notas del desempaquetado del firmware | `docs/evidence/firmware-a6000-3.21-ufu-analysis.txt` |
| Configuración del firmware | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` |
| Análisis de UI/entry de 4.30 | `docs/camera-patches/smartremote-4.30-ui-analysis.md`, `D:\Project\SonyCamera\analysis_430\ui\report_ui_430.md` |
| Grafo de llamadas de 4.30 | `D:\Project\SonyCamera\analysis_430\callgraph\detail.txt`, `comparison.txt`, `original_edges.txt`, `patched_edges.txt`, `original.dex`, `patched.dex` |
| Desensamblado de la pila de red de 4.30 | `docs/evidence/smartremote-4.30-netstack-inspect.txt`, `D:\Project\SonyCamera\analysis_430\netstack\inspect_dex.out` |
| APKs | `camera-patches\SmartRemote-a6000-original-v4.30.apk`, `SonyLiveMonitor-a6000-avcontent.apk` |
| Lógica de reescritura del lado del teléfono | `android\app\src\main\java\com\otoniel\sonylivemonitor\CameraHostRewriter.kt`, `SonyCamera.kt`, `ios\SonyLiveMonitor\SonyCamera.swift` |
| Copias compactas de evidencia dentro del repositorio | `docs/evidence/` (véase `docs/evidence/README.md`) |

Hashes reverificados (L1):

| Artefacto | SHA-256 |
|---|---|
| `FirmwareData_ILCE6000V321.dat` | `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f` (idéntico antes y después del desempaquetado; véanse las notas del firmware) |
| APK original 4.30 | `882542cb953404e823558578534b67364e1980b414002d1a0278d8223c23df4a` |
| APK parcheado (línea base avContent) | `6bac7525942b71bc5bfa5eff1c66b8f0cb95df8f242d5eaf0b475fca7e48025f` |
| `classes.dex` original | `c32ae436f0a7a12feea43ed8f189cc6188790ee1ce6e0a60294b2433013a71eb` |
| `classes.dex` parcheado | `824b6f8044aabaf2a0ba96a6072ba3136131ee7ec439b57016ad2c3fdc0fed55` |

---

## 1. Línea base del firmware: 3.21 desempaquetado; el Smart Remote 2.11 incluido no es el APK 4.30

| Conclusión | Evidencia | Nivel |
|---|---|---|
| El UFU/`.dat` de la ILCE-6000 3.21 se desempaquetó con el `fwtool.py` público; no se produjo flasheo y el hash de origen no cambió. | Las notas del firmware líneas 1–16 registran `python ufu_analysis/fwtool.py/fwtool.py unpack -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked`; el FDAT se descifró con doble AES-ECB de `CXD90014`. | L1 |
| `config.yaml` muestra `version: '3.21'`, `model: 0x41030035`, `crypterName: CXD90014`, `region: 0`; la cabecera del FDAT descifrado es `UDTRFIRM`. | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` líneas 2, 30, 32 y notas del firmware líneas 22–29. | L1 |
| El `nflasha15` desempaquetado contiene `SmartRemote.apk/.odex` con paquete `com.sony.imaging.app.srctrl`, `versionName` **2.11**. | Notas del firmware líneas 39–46, 94–96. | L1/L3 |
| Tanto `SmartRemote-a6000-original-v4.30.apk` como el APK parcheado del proyecto declaran `versionName` **4.30**; el paquete original es `com.sony.imaging.app.srctrl`. | Análisis del `AndroidManifest.xml` de ambos APKs: `versionName=4.30`. | L1 |
| Por tanto, el firmware 3.21 incluye la versión 2.11, mientras que los APKs del proyecto son la 4.30. El comportamiento STA/WPS de la 2.11 no puede asumirse para la 4.30. | Comparación de metadatos de versión. | L3 |

Nota adicional: el firmware 2.11 sí tiene rutas STA/WPS de infraestructura (`wlan_tool load`, `dhcpcd -B ath0`, ajustes de enrollee WPS en `wpa_supplicant.conf`, estados `NwWps*`), pero esa evidencia se aplica solo a la **combinación firmware/app 2.11** y no prueba que el APK 4.30 siga exponiendo un punto de entrada. Notas del firmware líneas 70–92; nivel L3.

---

## 2. Cadena de arranque original de 4.30: reinicio de Wi-Fi y creación automática del P2P GO

Cadena de llamadas de la 4.30 original (grafo de llamadas DEX / bytecode, L1):

1. `SRCtrlRootState.onResume()`
   - Registra `WIFI_STATE_CHANGED`, `DIRECT_STATE_CHANGED`, `GROUP_CREATE_*` y broadcasts relacionados (`detail.txt:371–454`).
   - Cuando `getWifiState()` no es `DISABLED`, registra `Disable Wi-Fi for initialization` y llama a `WifiManager.setWifiEnabled(false)` (`detail.txt:455–465`). Cuando ya está en `DISABLED`, registra `Clean start Wi-Fi` y llama a `setWifiEnabled(true)` (`detail.txt:499–504`). La rama `WIFI_STATE_DISABLED` también programa un activador retardado de Wi-Fi que lo vuelve a poner en true (punto 6 del análisis de UI).
2. `handleWifiStateChanged(int)` llama a `IWifiP2pManager.setDirectEnabled(true)` en la rama `WIFI_STATE_ENABLED` (`detail.txt:176–202`; `netstack-inspect.txt:1690`).
3. `handleDirectStateChanged(int,int)` entra en `startGroupOwner()` en la rama de activación (`detail.txt:89–112,152`). El reintento ante fallo `handleGroupCreateFailure()` también llama a `startGroupOwner()` (`detail.txt:154–173`).
4. `startGroupOwner()` fija el sufijo del SSID y llama a `IWifiP2pManager.startGo(...)` según los parámetros persistidos/por defecto (`detail.txt:267–368`).
5. `WifiP2pManagerJb.startGo()` → `WifiP2pExtManager.createGroup(channel, listener)` (`netstack-inspect.txt:753–762`); `WifiP2pManagerGb.startGo()` → `DirectManager.startGo(...)` (`detail.txt:53–88`; comparación del callgraph).

Conclusiones:

| Conclusión | Nivel |
|---|---|
| La 4.30 original apaga el Wi-Fi, lo vuelve a encender y entra en la cadena de creación de grupo P2P GO durante `onResume()`; las aristas de llamada estáticas están completas. | L1 |
| `WifiManager.setWifiEnabled(false)` de Android desmonta una asociación STA existente, así que lanzar la 4.30 interrumpe una conexión existente a un AP de terceros. | L2 (semántica de plataforma; sin logcat de hardware) |
| Los nueve métodos clave del APK parcheado son idénticos al original tras la normalización; el parche avContent no cambió esta cadena de arranque. | L1 (`smartremote-4.30-callgraph-comparison.txt:1–9`) |

---

## 3. La versión 4.30 no tiene ruta de «unirse a un AP existente / seleccionar SSID»; WPS no es aprovisionamiento de infraestructura

| Conclusión | Evidencia | Nivel |
|---|---|---|
| El grafo completo de llamadas DEX no contiene llamadas STA de `WifiManager.addNetwork`, `startScan`, `getScanResults` ni `WifiConfiguration` de escaneo/config/conexión. | Sin coincidencias en `analysis_430\callgraph\original_edges.txt`; punto 4 del análisis de UI. | L1 |
| No se encontró ninguna entrada de layout para «seleccionar SSID / unirse a red / cliente AP». El launcher del manifiesto es `SRCtrl`; el estado raíz es `SRCtrlRootState`. | Puntos 3–4 del análisis de UI; análisis del manifiesto. | L1 |
| WPS PBC/PIN se dispara por una solicitud de aprovisionamiento de un peer y entra en los estados `NwWpsPbc*` / `NwWpsPin*`. La capa inferior llama a `WifiP2pManagerFactory.IWifiP2pManager.startWpsPbc/startWpsPin` → `WifiP2pExtManager.connect(..., WifiP2pConfig, ...)` (JB) o `DirectManager.startWpsPbc/startWpsPin` (GB). | `original_edges.txt:53707,53719,54242,54252,54272,54367,54593`; punto 4 del análisis de UI. | L1 |
| Por tanto, WPS en la 4.30 es **P2P GO aceptando un peer mediante WPS**, no la cámara convirtiéndose en cliente STA de un AP de infraestructura de terceros. | Las llamadas están todas en el lado de `wifiWrapper` / `WifiP2pExtManager` / `DirectManager`, no en la API STA de `WifiManager`. | L2 |

Distinción importante: el firmware 2.11 tiene capacidad STA/WPS, pero no se encontró ninguna ruta UI/de llamadas correspondiente en el APK 4.30. No deben confundirse ambos (L3).

---

## 4. El parche avContent: sustancia y límites

### 4.1 Contenido del parche

| Elemento | Conclusión | Evidencia | Nivel |
|---|---|---|---|
| `PfBugAvailability.encodeAtPlay()` | Cambió de una prueba condicional a un **retorno constante**. El bytecode parcheado es `12 00 0f 00`, es decir `const/4 v0, #0; return v0`, **siempre false**, no siempre true. | Comparación de las insns crudas de `encodeAtPlay()` original/parcheado; la original son 21 unidades de código, la parcheada 2. | L1 |
| `OrbAndroidServiceEx.onBind()` | Sin cambios. 180/180 instrucciones coinciden tras la normalización; la rama sigue siendo `sget-boolean encodeAtPlay; if-nez → saltar; add /sony/avContent`. | `netstack-inspect.txt:856–876`; diff normalizado = 0. | L1 |
| Por qué «siempre false» habilita avContent | Cuando `if-nez` es true, la ejecución salta al offset absoluto 48 y omite el registro de avContent. La constante `0` hace que el código caiga en `add("/sony/avContent", SRCtrlAvContentServlet)`. | `netstack-inspect.txt:870–876`. | L1/L2 |
| Lista de modelos | La `ModelInfo$1.<init>()` original añade `ILCE-7, ILCE-7R, ILCE-5000, ILCE-6000`; la parcheada conserva solo `ILCE-7R, ILCE-5000`, de modo que `ILCE-6000` y `ILCE-7` se eliminan de `movieRecNotSupportedModelName`. | Comparación de instrucciones DEX; `ModelInfo.<clinit>()` asigna `ModelInfo$1` a `movieRecNotSupportedModelName`. | L1 |
| Paquete / versión | El `package` del manifiesto cambió de `com.sony.imaging.app.srctrl` a `mod.sony.imaging.app.srctrl`; `versionName` sigue siendo `4.30`. Los nombres de clase DEX siguen usando `Lcom/sony/...`; es un renombrado a nivel de manifiesto. | Análisis del manifiesto original/parcheado; estadísticas de prefijos de clases DEX. | L1 |
| Assets / plantillas / librerías nativas | Comparación de hashes por entrada ZIP: todas las entradas `assets/*` y `lib/*` son idénticas; `scalarwebapi_template_dd.xml` y `scalarwebapi_noAvContent_template_dd.xml` no cambiaron. Los límites de «sin cambios» son solo estas categorías: `resources.arsc`, algunos `res/drawable-*/*.png` y los ficheros de firma cambiaron. | Diff SHA-256 por entrada del APK: 81 entradas cambiadas, con `assets changed=[]`, `lib changed=[]`. | L1 |
| ¿Cambió el parche la inicialización de red? | No. Para 360 métodos relacionados a lo largo de `SRCtrlRootState`, `network/wifiWrapper`, `network/dd`, `webapi/service/OrbAndroidServiceEx`, `ssdpdevice`, `ServerBuilder` y `HttpServerJni`, el diff semántico normalizado = 0. | Comparación DEX normalizada; los nueve métodos clave también coinciden en la comparación del callgraph. | L1 |

### 4.2 Corrección terminológica

Si este cambio se describe como «`encodeAtPlay()` cambiado a siempre true», hay que separar dos significados:

- **Significado funcional**: la disponibilidad de avContent queda forzada a activada, así que «siempre disponible» es aceptable.
- **Significado de campo / bytecode**: `PfBugAvailability.encodeAtPlay:Z` es constantemente **0 / false**. Como `onBind()` usa la rama invertida de «saltar si no cero», la constante false habilita la ruta de registro de avContent.

Los cambios futuros y las pruebas de regresión deben usar el significado de campo para evitar invertir la polaridad del booleano.

---

## 5. Servicios de red y descubrimiento

| Conclusión | Evidencia | Nivel |
|---|---|---|
| `OrbAndroidServiceEx.onBind()` registra `/sony/camera`, `/sony/avContent` (forzado por el parche), `/liveview/liveviewstream`, además de `/sony/index.html`, `/postview`, `/continuous`, `/sony/accessControl`, etc. | `netstack-inspect.txt:856–937`, especialmente líneas 867, 874, 920. | L1 |
| `ServerBuilder.<init>(int)` fija el campo Java `host` a la cadena `0.0.0.0`; `build()` se lo pasa a `HttpServerJni`; `open()` llama a `jniCreate(mPort, mHost, mBacklog)` y `jniOpen(...)`. | `netstack-inspect.txt:1430–1459,1494–1516`. | L1 |
| «El nativo realmente enlaza todas las interfaces» está sin verificar: el APK contiene solo la arista de llamada JNI, no la implementación nativa. Este informe no extrapola un resultado de escucha en ejecución a partir del valor por defecto de Java. | El límite JNI termina en `com.sony.mexi.server.jni.HttpServerJni`. | L3/L4 |
| La plantilla XML de descripción deja fijo `av:X_ScalarWebAPI_ActionList_URL` en `http://192.168.122.1:8080/sony`. | `_camera_patch_extract\assets\scalarwebapi_template_dd.xml` líneas 35, 40, 45, 50; mismo valor en la plantilla `noAvContent`. | L1 |
| El proceso SSDP en sí no deja fija esa IP: `SsdpDevice.getIpAddress()` enumera NICs para IPv4 y excluye `127.0.0.1` / `0.0.0.0`. | `netstack-inspect.txt:20–68`. | L1 |
| Las apps de teléfono Android/iOS reescriben las URL cuando descubren el host legacy y conocen la IP real de la cámara; solo cambia el host, conservando esquema/puerto/ruta/query/fragmento. | `CameraHostRewriter.kt:8–15,31–59`; `SonyCamera.kt:194–204`; `SonyCamera.swift:206–235`. | L1/L2 |
| El `sony_camera.py` de escritorio en Python: `_endpoint_from_description()` solo extrae la URL declarada y añade `/camera`; no se encontró ninguna reescritura equivalente. | `sony_camera.py:60–72`. | L1 |

Implicación: aunque la cámara reciba una dirección DHCP de un AP de terceros, el XML de descripción puede seguir anunciando `192.168.122.1`. La reescritura del teléfono corrige la URL, pero eso no equivale a que la 4.30 tenga capacidad de aprovisionamiento STA.

---

## 6. Conclusión general y dirección de implementación

### 6.1 Conclusión vigente al momento del análisis

1. **El parche avContent existente no pudo conservar un AP de terceros.** No tocó el reinicio de Wi-Fi de `onResume()` y no eludió `setDirectEnabled(true)` → `startGroupOwner()` → `createGroup/startGo`; la normalización DEX probó que estas rutas coincidían con las originales. (L1 + L2)
2. La 4.30 original y la parcheada no ofrecían ninguna ruta de UI ni de llamadas para «unirse a un AP existente / seleccionar SSID / cliente AP»; WPS pertenece al lado P2P. (L1/L2)
3. La app 2.11 incluida en el firmware 3.21 tuvo históricamente modo de infraestructura STA/WPS, pero es un artefacto distinto y no puede tratarse como una capacidad ya existente de la 4.30. (L3)
4. El parche avContent solo expuso avContent y eliminó los límites de grabación de vídeo en dos modelos. La inicialización de red, el arranque P2P y el anuncio de IP de la plantilla de descripción quedaron intactos. (L1)

### 6.2 Selección de modo explícita requerida (L4 al momento del análisis, ya implementado)

La separación de arranque propuesta era:

- **Modo P2P_GO (conservar el comportamiento actual)**: mantener la inicialización `setWifiEnabled(false/true)`, la creación de grupo P2P GO y la semántica de dirección por defecto `192.168.122.1`.
- **Modo INFRA_STA (nuevo)**:
  1. Omitir `setWifiEnabled(false)` y el `setWifiEnabled(true)` retardado en `SRCtrlRootState.onResume()`;
  2. Omitir `setDirectEnabled(true)` en `handleWifiStateChanged`, y no entrar en `startGroupOwner()` desde `handleDirectStateChanged` / `handleGroupCreateFailure`;
  3. No llamar a `WifiP2pManagerJb.createGroup` / `DirectManager.startGo`, y no entrar en los supuestos exclusivos de GO `STA_CONNECTED` / `STA_DISCONNECTED`;
  4. Reutilizar una conexión existente desde los ajustes Wi-Fi del sistema (`wpa_supplicant.conf` del lado del firmware, `dhcpcd -B ath0` y el estado de conexión existente), y arrancar `OrbAndroidServiceEx` / SSDP después del DHCP;
  5. Mantener la reescritura de host legacy del lado del teléfono con `CameraHostRewriter`; si el lado de la cámara debe ser autoconsistente, reescribir también `192.168.122.1` en la plantilla de descripción;
  6. Verificar en hardware: el enlace nativo de `HttpServerJni`, la selección de interfaz SSDP y la alcanzabilidad de liveview/avContent tras cambios de dirección STA.

El enfoque implementado está documentado en `smartremote-4.30-ap-mode-implementation.md`.

### 6.3 Comprobaciones de aceptación (L4)

- La cámara se une primero a un AP de terceros y recibe una dirección fuera de `192.168.122.x`; se lanza la app modificada; la asociación al AP no se desmonta.
- No se crea ningún grupo `DIRECT-*`; no se registra ninguna llamada a `createGroup/startGo`.
- La URL de ActionList anunciada por SSDP apunta a la dirección DHCP real, o el teléfono la reescribe a esa dirección.
- `/sony/camera`, `/sony/avContent` y `/liveview/liveviewstream` son alcanzables en la dirección STA; el enlace nativo y la selección multi-NIC/firewall no son ambiguos.
- Volver al modo P2P_GO no provoca regresión en el flujo original `192.168.122.1`.

---

## 7. Elementos no verificados

| Elemento | Estado |
|---|---|
| Logcat de hardware / temporización de eventos Wi-Fi | No hecho; este informe es una conclusión estática. |
| Si `HttpServerJni` enlaza nativamente `0.0.0.0` | No hecho; solo está probado el valor por defecto de Java. |
| Implementación de firmware/sistema de `com.sony.wifi.direct.DirectManager` y `WifiP2pExtManager` | Fuera del APK; las clases del sistema no se descompilaron. |
| Compatibilidad del modo INFRA_STA con firmware 3.21 + APK 4.30 | No implementado ni probado al momento del análisis; posteriormente implementado de forma estática, aún requiere validación en hardware. |
| Relación de origen/actualización entre el APK 4.30 y el 2.11 incluido | Sin resolver; solo se confirmó que las versiones difieren. |
