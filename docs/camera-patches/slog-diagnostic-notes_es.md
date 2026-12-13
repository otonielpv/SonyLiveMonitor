# Instrumentación de log a archivo de SLog (build de diagnóstico)

[English](slog-diagnostic-notes.md) · [中文](slog-diagnostic-notes_zh.md)

## Ubicaciones del log (doble ruta, ambas se escriben en cada línea)
1. `/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log` — siempre escribible
   (el APK base también escribe ahí su archivo DD). Esta es la ruta de respaldo que
   sí funcionó en la ejecución anterior, aunque no apareció nada en la sdcard.
2. `/mnt/sdcard/srctrl_debug.log` — solo utilizable cuando hay una tarjeta SD insertada.
   Vacío antes = no hay tarjeta o el montaje es de solo lectura; NO es señal de que la
   instrumentación se ejecutara cero veces.

## Obtener el log sin adb / root
- Primera ejecución de prueba. Si se produce el congelamiento, apaga y enciende la
  cámara, luego vuelve a lanzar la app UNA sola vez y sal de inmediato — esto añade
  entradas nuevas que demuestran que el archivo existe.
- La copia del directorio data vive en el almacenamiento privado de la app. Dos formas de sacarla:
  a) adia64: comprobar si el dispositivo expone los directorios de datos de la app.
  b) Si la cámara expone el /data/data de la app mediante algún servicio de depuración
     del OEM, úsalo; si no, la ruta de la sdcard es el canal práctico — inserta una
     tarjeta formateada y las mismas líneas aparecerán allí automáticamente.


## Qué se añadió (build de diagnóstico sobre el parche del diálogo de apmodes)
- `SLog.smali`: líneas de marca de tiempo + nombre de hilo, modo append, a prueba de fallos.
- `SLog$Heartbeat`: hilo daemon, escribe `heartbeat alive #N` cada 5 s.
  Distingue «proceso vivo pero colgado» (los heartbeats continúan) de
  «proceso muerto» (los heartbeats se detienen) cuando la cámara se congela.
- Captura de crashes: `AppUncaughtExceptionHandler.uncaughtException` ahora escribe
  `CRASH thread=<name>` más la traza de pila completa en el mismo log antes de retornar.
- Instrumentado (entrada + retornos clave/decisiones de rama):
  SRCtrlRootState `<init>`, onResume (entrada, diálogo mostrado, rama wifi,
  llamada/retorno de startStaServices), onPause, handleEvent (action),
  handleWifiStateChanged(state), handleDirectStateChanged(current),
  handleGroupCreateSuccess (entrada + retorno de ssdp enqueueStartServer +
  retorno de wsController.start), handleGroupCreateFailure(err),
  handleStationConnected/Disconnected, startGroupOwner,
  startStaServices (antes/después de handleGroupCreateSuccess),
  goToFatalErrorState, delayedGoToFatalErrorState, invokeFinishProcess,
  notifyStatus, NetworkModeDialog.show, clic en el diálogo (índice del item).

## Verificación realizada
- Compilado mediante build_ap_modes.py (apktool d -r -> parches smali -> b -> SignV1 -> zipalign).
- Verificación estática de tokens superada; apksigner verify (v1 JAR) superado.
- APK final re-baksmaliado; los 30 métodos de SRCtrlRootState escaneados en busca de
  registros v crudos fuera de rango tras incrementar .locals: 0 problemas.
- SHA-256: ca4a23e0557ea858b91c59afcc5c95fe2e8fb6af1edf7bfe44bb0cd2f57c15d1

## Protocolo de prueba (instalación única)
1. Instalar y lanzar la app. Aparece el diálogo.
2. Elegir un modo; reproducir el congelamiento.
3. Reiniciar la cámara si es necesario, copiar `/mnt/sdcard/srctrl_debug.log`
   mediante adia64 (almacenamiento masivo).
4. Interpretación clave:
   - el log termina con heartbeats -> el hilo principal está colgado (anota la última línea real)
   - aparece `CRASH thread=...` -> excepción no capturada con traza de pila
   - nada después de `SR: onResume enter` -> congelamiento dentro de onResume
   - `STA: calling handleGroupCreateSuccess` sin `returned` ->
     bloqueo dentro del arranque del servidor SSDP/WebAPI

## Notas de implementación
- El código nuevo está en camera-patches/_slog_patch.py; build_ap_modes.py llama a
  write_slog_classes / patch_uncaught_handler / patch_slog_entries dentro de
  patch_tree, además de llamadas explícitas a SLog en onResume/startStaServices/diálogo.
- Restricción de orden: patch_slog_entries debe ejecutarse después de patch_on_resume_dialog,
  pero sus inserciones de entry() no deben romper los anclajes posteriores de patch_*
  (por eso el log de entrada de handleGroupCreateFailure va justo después de .prologue).
- Trampas de anclaje encontradas: la firma de enqueueStartServer es
  (ServerConf; SsdpDevice$DdStatusListener;)Z; el anclaje de patch_on_resume_dialog
  es el prólogo original, no el texto posterior al diálogo.
