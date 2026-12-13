# Matriz de pruebas 2026-12-13 — línea de parche apmodes STA

[English](apmodes-test-matrix.md) · [中文](apmodes-test-matrix_zh.md)

**Compilación actual: `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` —
verificado en dispositivo y funcionando (STA + P2P).**

SHA-256: `d22803e06d3d009f2d9ba54b74f4e291249c29a45182ac819ded3caea81319f9`

## Serie L (rev12+, sobre rev11 K-memlog)

La arquitectura de registro no cambia (búfer circular SLog en memoria servido en
`http://<camera-ip>:8099/`). Las capturas de verificación en dispositivo están en
[`../evidence/device-logs/`](../evidence/device-logs/).

| Compilación | Cambio | Veredicto en dispositivo |
|---|---|---|
| L-writerbuf | SLog: cola + hilo único de escritura (el dalvik antiguo rechaza `static synchronized`) | superada |
| L2-pubbuf | el búfer de escritura se hace público para el acceso entre clases | superada |
| L3-sotimeout | el servicio HTTP 8099 recibe `setSoTimeout(3000)` — una conexión silenciosa ya no puede bloquear indefinidamente el servicio de logs | superada |
| L4-stahook | ruta rápida STA: la rama ENABLED de `handleWifiStateChanged` (pswitch_0) limpia el filtro de acciones y llama directamente a `connectStaPhase2` | **reinicio duro** en STA — [`l4-sta-capture.txt`](../evidence/device-logs/l4-sta-capture.txt), análisis en [`../handoff/STATUS_AND_PROBLEM.md`](../handoff/STATUS_AND_PROBLEM.md) |
| L5-fieldfix | el campo estático `staPhaseB` se emite correctamente en el DEX (corrige `VFY: unable to resolve static field 14485 (staPhaseB)`) | instalación OK |
| L6-ssid | la detección de conexión exige un SSID Wi-Fi real mediante `WifiInfo.getSSID()` (se rechazan `<unknown ssid>` / `<no ssid>` / `""`) | **flujo STA alcanzó NwWaitingState**: `STA IPv4 found 10.19.3.69` → `GROUP_CREATE_SUCCESS` fabricado → `ssdp enqueueStartServer ret: 1` ([`l6-sta-capture.txt`](../evidence/device-logs/l6-sta-capture.txt)). Residual: elegir de nuevo el modo en una ejecución posterior todavía podría reiniciar la cámara de forma dura (señal de GraphicsHAL antes del reinicio) |
| **L7-ssidip** | puerta de Readiness SSID + IP: se exige un SSID real y la IPv4 resuelta se conserva en el campo estático `staIp` | **compilación final funcionando en dispositivo** — STA y P2P utilizables |

## Requisito de uso (STA)

La cámara debe estar ya unida al router **antes** de arrancar el Smart Remote
parcheado: añade primero el punto de acceso en los **ajustes Wi-Fi de la propia
cámara** y después lanza la app y elige **Mantener la Wi-Fi actual (STA)**. Elegir
STA antes de que la cámara se haya asociado deja la app atascada en la pantalla
de conexión.

---

# rev11 — K-memlog (registro en memoria al estilo OpenMemories-Tweak)

Veredicto de rev10 (dispositivo): la cámara se conectó al router CON una IP (un
curl desde el PC a http://192.168.1.3:8099/ fue respondido por nuestro hilo
HTTP) pero la respuesta fue "(no log yet)" — **el archivo de log nunca existió: el
registro en archivo NUNCA funcionó en esta cámara** (las 4 rutas fallaron en
silencio). La UI seguía atascada en la pantalla de espera de P2P.

Referencia clave (proporcionada por el usuario): OpenMemories-Tweak (ma1co) — su
Logger es un StringBuffer puramente en memoria, SIN escrituras a archivo en
ningún sitio; además demuestra en el dispositivo que
`WifiInfo.getIpAddress()` + `NetworkInfo.isConnected()` dan la IP y que la
`Intent("com.sony.scalar.app.wifisettings.WifiSettings")` solo con acción abre
los ajustes Wi-Fi de la cámara.

## Cambio de rev11 (arquitectura de registro, estilo Tweak)

- SLog es ahora un búfer circular en memoria (`SLog$Mem`, StringBuffer, tope de
  32 KB, append sincronizado). Sin ninguna E/S de archivo — el hilo de
  escritura/cola/rutas/recorte se eliminan por completo (esto también elimina un
  error latente de corrupción de registros en el antiguo recorte).
- `http://<camera-ip>:8099/` sirve el búfer directamente. Cada latido (5 s),
  intento de sondeo, elección de diálogo y transición de fase es ahora visible
  mediante curl.
- Todo lo demás sin cambios respecto a rev10 (comprobación de conexión mediante
  NetworkInterface, fallback a WifiSettings a los 30 s, timeout de 10 min,
  broadcast GROUP_CREATE_SUCCESS fabricado).

## Pasos de prueba (una sola instalación)

1. Desinstala la compilación anterior, instala `SonyLiveMonitor-a6000-apmodes-K-memlog.apk`.
2. Lanzar → diálogo → **Conectar al router (STA)**.
3. Espera ~10 s y después, desde el PC: `curl http://<camera-ip>:8099/`.
   El log mostrará exactamente en qué punto está el flujo:
   - `SR: STA IPv4 found - firing GROUP_CREATE_SUCCESS` como ÚLTIMA línea
     (los latidos continúan) → la cadena de broadcast se queda colgada (principal
     sospechoso: NwStandbyState.saveConfiguration sin Direct habilitado) → la
     siguiente compilación la evita.
   - `SR: STA waiting DHCP, try #N` en bucle → la cámara no tiene IPv4 después
     de todo.
   - nada después de la selección del diálogo → problema en la ruta
     startStaConnect.
4. P2P: comportamiento original.

SHA-256: 8341a48f5214e2155658d83d32bd0f1129b5cda4a971a8b3b6609363f7e63a0b

Nota de instalación: la primera compilación K falló con
INSTALL_FAILED_DEXOPT — SLog$Mem.append usaba un registro StringBuffer como
origen de un int (fallo duro del verificador de Dalvik) y
const/16 0x8000 desbordaba el signo-16 (-32768, recorte siempre verdadero) →
0x7fff. El escaneo de índices de registro no puede detectar confusión de tipos;
solo el dexopt en dispositivo puede hacerlo.

## Verificación realizada (estática, sin dispositivo)

- APK final re-desensamblado con baksmali: SLog → append de SLog$Mem
  (w/wDirect), Http readLog → Mem.dump, sin Writer.start en onResume.
- Escaneo de registros del paquete srctrl, 275 métodos: 0 violaciones.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

Veredicto de rev9 (dispositivo): la cámara se asoció al punto de acceso del
teléfono (el punto de acceso mostraba la cámara conectada) pero la app se quedó
en STANDBY "Wi-Fi待机..." — el sondeo vigilaba `WifiInfo.getIpAddress()`, que
permanece en 0 en esta cámara porque el DHCP se ejecuta en la pila nativa
(wlan_tool dhcpcd_ath0), no a través de WifiInfo de Android. La asociación
tuvo éxito; la visibilidad de la IP no.

## Cambio de rev10

Detección de conexión reemplazada: StaConnectPoll ahora enumera
`NetworkInterface.getNetworkInterfaces()` (omite "lo", cualquier Inet4Address
no-loopback = conectado) — ve IPs de CUALQUIER fuente DHCP (Android o dhcpcd
nativo). La fase B se simplifica para iniciar siempre el sondeo. Timeout de 300
intentos (10 min); WifiSettings (con ComponentName + try/catch) se abre en el
intento 15 (30 s) como fallback.

## Pasos de prueba (una sola instalación)

1. Desinstala la compilación anterior, instala `SonyLiveMonitor-a6000-apmodes-J-ipscan.apk`.
2. Diálogo → **Conectar al router (STA)**.
3. Esperado: la cámara se asocia (el punto de acceso/router la muestra) → el
   sondeo encuentra la IPv4 de la interfaz → pantalla de ESPERA con el SSID del
   router → descubrimiento SSDP desde el teléfono.
4. P2P: comportamiento original.
5. Datos de fallo: `http://<camera-ip>:8099/` con la app viva.

SHA-256: 68c2f23e8ab238d352c2af1a591226cfed6bfbbbfd12cb51f60d8e4a4377ac7b

## Verificación realizada (estática, sin dispositivo)

- APK final re-desensamblado con baksmali: NetworkInterface/getInetAddresses/isLoopbackAddress
  presentes en StaConnectPoll; getIpAddress eliminado por completo.
- Escaneo de registros del paquete srctrl, 275 métodos: 0 violaciones.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

---

# rev9 — I-launchfix (superada, se conserva por historial)

Veredicto de rev8: **sin congelamiento** — AlertDialog$Builder era el origen
del congelamiento; el diálogo plano estilo store + reentrada diferida funciona.
Evidencia fotográfica: rev8 en STA se quedó en STANDBY para siempre —
WifiSettings nunca apareció. Causa raíz: el startSettings del store hace
`Intent(action).setComponent(ComponentName(
"com.sony.scalar.app.wifisettings", "...WifiSettingsActivity"))`; nosotros pasábamos
solo la acción → la resolución lanzó una excepción → SafeBroadcastReceiver la
tragó → el sondeo nunca arrancó. rev9 = el sondeo arranca de inmediato;
WifiSettings (acción + ComponentName + try/catch) en el intento 15; fatal en el
150. Mecanismo del store confirmado: ScalarAMarketStarter (WifiEnabler +
showStatus "正在连接 SSID:AirStation" + updateConnectionState + startBrowser) NO
conecta por sí mismo — el SISTEMA reconecta automáticamente al AP guardado.

Veredicto de rev8 (dispositivo): **sin congelamiento** — AlertDialog$Builder era
el origen del congelamiento; el diálogo plano estilo store + reentrada diferida
funciona. Evidencia fotográfica: rev8 en STA se quedó en la pantalla de STANDBY
("Wi-Fi待机...") para siempre — la UI de WifiSettings del sistema nunca apareció.

## Diagnóstico + corrección de rev9

Mecanismo del store confirmado (ScalarAMarketStarter): WifiEnabler (solo activa
Wi-Fi) + su propia pantalla de progreso ("正在连接... SSID:AirStation" =
showStatus) + receptor de estado de conexión + startBrowser. **El store no
conecta por sí mismo — el SISTEMA reconecta automáticamente al AP guardado en
cuanto el Wi-Fi está encendido.** startSettings() es solo un fallback y hace
`Intent(action).setComponent(
ComponentName("com.sony.scalar.app.wifisettings",
"com.sony.scalar.app.wifisettings.WifiSettingsActivity"))` — nosotros pasábamos
solo la acción; la resolución lanzó la excepción, SafeBroadcastReceiver la
tragó, el sondeo nunca arrancó → espera infinita.

rev9: fase B = comprobación de IP → si hay IP: dispara GROUP_CREATE_SUCCESS; si
no, arranca StaConnectPoll de inmediato; el sondeo abre WifiSettings (acción +
**ComponentName** + try/catch, registrado) en el intento 15 (30 s) si sigue sin
haber IP; fatal en el intento 150 (5 min). La reconexión automática del sistema
gestiona el caso normal; el menú 图三 aparece solo cuando no existe un perfil
guardado.

## Pasos de prueba (una sola instalación)

1. Desinstala la compilación anterior, instala `SonyLiveMonitor-a6000-apmodes-I-launchfix.apk`.
2. Diálogo (lista simple, d-pad+OK) → **Conectar al router (STA)**.
3. Esperado: un breve "Wi-Fi待机" → el sistema se conecta automáticamente al
   AP guardado (p. ej. AirStation) → la app salta a la pantalla de ESPERA con el
   SSID del router → SSDP en el teléfono.
   Si no hay AP guardado: tras ~30 s se abre el menú nativo 网络设置
   (WPS按压/访问点手动设置/热点) — conéctate ahí; la app continúa
   automáticamente.
4. P2P: comportamiento original como en la compilación avcontent.
5. Datos de fallo: `http://<camera-ip>:8099/` con la app viva.

SHA-256: d6230d8e6c0f5506d2bb31b26637eebd3196ab6245c878e0037167b1d8e77c75

## Verificación realizada (estática, sin dispositivo)

- APK final re-desensamblado con baksmali: launchWifiSettings con ComponentName
  explícito + try/catch presentes; StaConnectPoll llama a access$launchSettings
  en el intento 15; la fase B arranca el sondeo sin lanzar la UI.
- Escaneo de registros del paquete srctrl, 275 métodos: 0 violaciones.
- apksigner V1 verify OK; python verify_ap_modes.py OK.

## Pregunta abierta (usuario): UI del menú nativo Scalar para el selector de modo

图三 (网络设置: WPS按压/访问点手动设置/热点) ES com.sony.scalar.app.wifisettings
— el menú nativo que abre nuestro flujo STA; el aspecto nativo ya llega ahí.
Convertir NUESTRO selector a un diseño nativo de Scalar exige nuevos recursos
de layout (reconstruir los recursos con apktool en este firmware es de alto
riesgo) — pospuesto hasta que STA funcione de extremo a extremo.
