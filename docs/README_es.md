# Índice de documentación

[English](README.md) · [中文](README_zh.md)

Todos los documentos vivos existen en inglés (nombre base), chino (`_zh`) y
español (`_es`) con los mismos nombres de archivo salvo el sufijo. Los archivos
de evidencia en bruto, los scripts y las descompilaciones se conservan en su
idioma original y no se traducen.

Empieza aquí:

- Instalar el parche de cámara + la app del móvil → [Primeros pasos](#primeros-pasos)
- Qué puede hacer la app → [Funciones de la app](#funciones-de-la-app)
- Cómo funciona el parche del lado de la cámara → [Parche de cámara (SmartRemote 4.30)](#parche-de-cámara-smartremote-430)
- Cómo se hizo la ingeniería inversa del firmware → [Análisis del firmware](#análisis-del-firmware)

<a id="primeros-pasos"></a>

## Primeros pasos

| Documento | Contenido |
|---|---|
| [`getting-started/installer-guide.md`](getting-started/installer-guide.md) | Instalador de escritorio de un botón: parchea la cámara sin línea de comandos. |
| [`getting-started/a6000-live-monitor-guide.md`](getting-started/a6000-live-monitor-guide.md) | Manual completo: cada paso a mano, solución de problemas y referencia si algo falla. |

<a id="funciones-de-la-app"></a>

## Funciones de la app

| Documento | Contenido |
|---|---|
| [`app/live-monitor-app.md`](app/live-monitor-app.md) | La app consolidada: app adaptada a STA + avContent, disparador con teclas de volumen, UI estilo cámara, línea de exposición en el HUD. |
| [`app/android-camera-style-ui.md`](app/android-camera-style-ui.md) | UI estilo cámara Android: referencias de maquetación, fuentes de iconos, detalles de comportamiento. |
| [`app/volume-shutter.md`](app/volume-shutter.md) | Diseño y pruebas del disparador con teclas de volumen. |
| [`app/ap-infrastructure-mode.md`](app/ap-infrastructure-mode.md) | Soporte STA/infraestructura en el móvil: `CameraHostRewriter` y reescritura de host cuando la cámara está en un router en lugar de su propio hotspot. |

<a id="parche-de-cámara-smartremote-430"></a>

## Parche de cámara (SmartRemote 4.30)

Los artefactos de compilación viven en [`camera-patches/`](../camera-patches/); la
compilación verificada en dispositivo actual es `SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`.

| Documento | Contenido |
|---|---|
| [`camera-patches/smartremote-4.30-ap-mode-analysis.md`](camera-patches/smartremote-4.30-ap-mode-analysis.md) | Análisis estático previo a la implementación: por qué el 4.30 original no puede mantener una conexión existente (niveles de evidencia, hashes, cadenas de llamadas). |
| [`camera-patches/smartremote-4.30-ap-mode-implementation.md`](camera-patches/smartremote-4.30-ap-mode-implementation.md) | El parche bimodal implementado: diálogo, ramas STA_KEEP/P2P, pipeline de compilación + verificación. |
| [`camera-patches/smartremote-4.30-ui-analysis.md`](camera-patches/smartremote-4.30-ui-analysis.md) | Análisis de UI/puntos de entrada del 4.30: reinicio del Wi-Fi y creación automática del GO al arrancar. |
| [`camera-patches/apmodes-test-matrix.md`](camera-patches/apmodes-test-matrix.md) | Matriz de pruebas y veredictos en dispositivo de cada revisión del parche (A…L7); L7 es la compilación verificada que funciona. |
| [`camera-patches/slog-diagnostic-notes.md`](camera-patches/slog-diagnostic-notes.md) | Notas de instrumentación SLog: canales de log, heartbeat, captura de fallos. |

<a id="análisis-del-firmware"></a>

## Análisis del firmware

| Documento | Contenido |
|---|---|
| [`firmware/firmware-a6000-3.21-analysis.md`](firmware/firmware-a6000-3.21-analysis.md) | Informe del firmware 3.21: contenedor UFU, descifrado, mapa de particiones, subsistema Android 2.3.7, arquitectura Wi-Fi/P2P/STA. |
| [`firmware/firmware-analysis-methodology.md`](firmware/firmware-analysis-methodology.md) | Metodología reproducible: reglas de solo lectura, herramientas, procedimiento de desempaquetado, análisis DEX, niveles de evidencia, canal de log en el dispositivo. |
| [`firmware/firmware-wifi-settings-review.md`](firmware/firmware-wifi-settings-review.md) | Revisión de los ajustes Wi-Fi: capacidad nativa de la cámara para unirse a un AP normal. |

## Evidencia (sin traducir)

[`evidence/README.md`](evidence/README.md) indexa la evidencia compacta apta para el
repositorio: configuración y manifiestos del firmware, el script embebido
`wlan_tool`, extractos de grafos de llamadas, scripts de parseo y
[logs capturados del dispositivo](evidence/device-logs/) (verificaciones STA L4/L6).

## Apps de referencia

[`reference-apps/`](reference-apps/) contiene apps de sistema descompiladas usadas
como implementaciones de referencia: `ScalarWebAPIDdService` (servicio de sistema de
descripción de dispositivo SSDP, AIDL `IDdService`) y `ScalarAMarket`.

## Archivo de traspaso (registros de archivo, chino)

Registros puntuales de la sesión de depuración del reinicio STA (estado L4),
conservados literalmente como historia:

- [`handoff/STATUS_AND_PROBLEM.md`](handoff/STATUS_AND_PROBLEM.md) — estado, evidencia del reinicio, hipótesis, restricciones.
- [`handoff/PROMPT_FOR_AI.md`](handoff/PROMPT_FOR_AI.md) — el brief de traspaso.
- [`handoff/smali_ref/`](handoff/smali_ref/) — smali de referencia (`SRCtrlRootState`, `SsdpDevice`, `ServerConf`, `SsdpDeviceJni`); la lógica de parche autoritativa es `camera-patches/build_ap_modes.py`.

## Referencias de diseño e iconos

- [`design-references/`](design-references/README.md) — capturas de UI de cámaras de móvil usadas como referencia de maquetación (no se empaquetan en la app).
- [`icons/`](icons/README.md) — iconos SVG aportados por el usuario convertidos a VectorDrawable.

## Notas de versión

[`RELEASE_NOTES.md`](RELEASE_NOTES.md) — cambios por versión y listas de descarga.
