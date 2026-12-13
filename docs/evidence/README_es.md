# Evidencia de análisis estático

[English](README.md) · [中文](README_zh.md)

Este directorio contiene la evidencia compacta usada por los informes de Smart Remote 4.30 / firmware. Se limita deliberadamente a archivos de texto y scripts pequeños; los 213 MB de payload del firmware, las imágenes descifradas, los archivos DEX extraídos y los 41 MB de grafos de llamadas en bruto quedan fuera del repositorio y pueden regenerarse con los comandos documentados.

| Archivo | Origen | Propósito |
|---|---|---|
| `firmware-config.yaml` | `ufu_analysis/unpacked/config.yaml` | Configuración de modelo/versión/criptografía del firmware 3.21. |
| `wlan-tool-embedded-script.txt` | `ufu_analysis/wlan_tool_embedded_script.txt` | Script embebido `wlan_tool` que muestra las interfaces STA/P2P y el comportamiento de `dhcpcd`. |
| `firmware-smartremote-2.11-AndroidManifest.xml` | desempaquetado del firmware (`app/SmartRemote.apk`) | Manifiesto decodificado del Smart Remote 2.11 incluido en el firmware. |
| `firmware-scalara-hotspot-AndroidManifest.xml` | desempaquetado del firmware (`app/ScalarAHotspot.apk`) | Manifiesto decodificado de la app de estado de hotspot de la cámara. |
| `smartremote-4.30-AndroidManifest.xml` | `analysis_430/ui/apk/AndroidManifest.xml` | Manifiesto decodificado del APK 4.30 original. |
| `smartremote-4.30-ui-report.md` | `analysis_430/ui/report_ui_430.md` | Informe original de UI/puntos de entrada; la fuente en chino se conserva como `smartremote-4.30-ui-report_zh.md`. |
| `callgraph-detail.txt` | `analysis_430/callgraph/detail.txt` | Cadenas de llamadas seleccionadas en torno a `SRCtrlRootState`. |
| `callgraph-comparison.txt` | `analysis_430/callgraph/comparison.txt` | Comparación normalizada de métodos entre el original y el parcheado. |
| `device-logs/l4-sta-capture.txt` `device-logs/l5-sta-capture.txt` `device-logs/l6-sta-capture.txt` `device-logs/l6-buf-dump.txt` | capturas de logcat / log de memoria 8099 en la cámara | Logs de verificación en dispositivo de las ejecuciones del parche STA serie L. |
| `scripts/` | Scripts de parseo de `analysis_430/` | Herramientas usadas para producir la evidencia DEX/manifiesto/grafo de llamadas. |

Las notas del desempaquetado del firmware y la salida de la inspección de la pila de
red se guardan en este directorio como `firmware-a6000-3.21-ufu-analysis.txt` y
`smartremote-4.30-netstack-inspect.txt`; las apps de referencia descompiladas
(`ScalarWebAPIDdService`, `ScalarAMarket`) viven en `../reference-apps/`.
Las capturas de verificación en dispositivo de las ejecuciones del parche serie L están
bajo [`device-logs/`](device-logs/) (ver `../camera-patches/apmodes-test-matrix.md`).
