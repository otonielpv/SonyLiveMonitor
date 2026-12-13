# Metodología de análisis de firmware

[English](firmware-analysis-methodology.md) · [中文](firmware-analysis-methodology_zh.md)

Cómo se analizaron el firmware 3.21 del a6000 y el APK de Smart Remote 4.30, para que el trabajo sea reproducible. El informe en sí es
[`firmware-a6000-3.21-analysis_es.md`](firmware-a6000-3.21-analysis_es.md); el flujo de trabajo del APK 4.30 comparte la misma disciplina de evidencia.

## 0. Reglas de seguridad (no negociables)

1. **Objeto de solo lectura.** Hashea el archivo de firmware antes y después con `sha256sum` y exige que ambos valores sean idénticos. No se conecta ninguna cámara durante el análisis estático, no se flashea nada, no se abre ningún archivo de firmware para escritura.
2. **Solo herramientas públicas**, fijadas por commit: [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE)
   (`pmca/firmware/__init__.py` localiza el `.dat`/el chunk FDAT) y
   [fwtool.py](https://github.com/ma1co/fwtool.py) (el descifrador y descompresor real).
3. **Cada afirmación tiene un nivel** (ver §4). Separa "los bytes prueban X" de "espero que el hardware haga X".

## 1. Toolchain

Todas las herramientas están bajo `D:/Project/SonyCamera/_tools` (Windows, Git Bash):

| Herramienta | Ruta / versión | Uso |
|---|---|---|
| JDK | `_tools/jdk/jdk-17.0.16+8` | `javac`/`keytool` para firmado de parches (`SignV1.java`) |
| Android build-tools | `_tools/android-sdk/build-tools/36.0.0` | `zipalign`, `dexdump`, `apksigner` |
| apktool | `_tools/apktool/apktool.jar` 2.9.3 | decodificar/reconstruir APK, baksmali |
| Python 3 | sistema | todos los scripts de análisis/verificación |
| fwtool.py / PMCA-RE | clonado en `ufu_analysis/` | descifrado y desempaquetado de firmware |

Clonación a través de un proxy local (si es necesario):
`git -c http.proxy=http://127.0.0.1:7890 clone --depth 1 <repo> <dir>`.

## 2. Procedimiento de desempaquetado de firmware

```bash
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # before
python ufu_analysis/fwtool.py/fwtool.py unpack \
  -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked
sha256sum firmware/FirmwareData_ILCE6000V321.dat   # after — must match
```

Orden de lectura del árbol desempacado:

1. `config.yaml` — modelo / región / versión / nombre del cifrador (te dice qué esquema de descifrado aplica antes de confiar en cualquier payload).
2. `firmware.tar_unpacked/0700_part_image/dev/` — imágenes de partición
   (`nflasha3` kernel, `nflasha7` herramientas Linux, `nflasha15` rootfs Linux/RTOS,
   `nflasha16` sistema Android). Las imágenes cramfs/squashfs se montan o descomprimen
   de solo lectura; `nflasha16` es la que contiene las apps de Android.
3. Dentro de `nflasha16`: `app/*.apk(.odex)` para la capa de apps,
   `build.prop`, `init.rc`, `etc/permissions/platform.xml`, `etc/wifi/*.conf`
   para los hechos de la plataforma.

## 3. Análisis de la capa Android

- **Manifestos**: decodificar con apktool o el parser puro de Python
  [`../evidence/scripts/axml.py`](../evidence/scripts/axml.py) — sin necesidad de Java.
- **DEX / odex**: baksmali vía apktool para smali; para preguntas rápidas
  (`¿el símbolo X se llama en algún lugar?`) los walkers puro de Python de DEX
  [`../evidence/scripts/dexparse.py`](../evidence/scripts/dexparse.py) /
  [`inspect_dex.py`](../evidence/scripts/inspect_dex.py) escanean todo el DEX
  en busca de referencias a strings/métodos en segundos.
- **Grafos de llamadas**: `q_disasm.py` genera volcados de aristas de método
  (`original_edges.txt`, `patched_edges.txt`); comparaciones normalizadas
  (`compare.py`) muestran exactamente qué cadenas añadió o eliminó el parche —
  ver [`../evidence/callgraph-comparison.txt`](../evidence/callgraph-comparison.txt).
- **Referencias deodexadas**: apps del sistema que valen la pena leer como referencia
  (por ejemplo, `ScalarWebAPIDdService`, `ScalarAMarket`) se mantienen decompiladas
  en [`../reference-apps/`](../reference-apps/).
- **Copias de evidencia**: extractos compactos, aptos para el repositorio (config, manifiestos,
  scripts embebidos, cadenas de llamadas seleccionadas) van a [`../evidence/`](../evidence/)
  con una tabla README; los árboles de varios GB permanecen fuera del repositorio y se
  regeneran con los comandos anteriores.

## 4. Niveles de evidencia

| Nivel | Significado | Redacción permitida |
|---|---|---|
| **L1** evidencia estática directa | nivel byte/instrucción/manifiesto/hash, recomputable de forma independiente | "el bytecode demuestra que la llamada existe" |
| **L2** conclusión estática derivada | L1 + semántica de plataforma / razonamiento de máquina de estados | "esta cadena de llamadas se activará" |
| **L3** comparación entre versiones | firmware 2.11 vs APK 4.30 vs código fuente del teléfono | "el lado del firmware solía tener esto" |
| **L4** sugerencia de diseño | propuesto, no medido | "por verificar" |

Los informes deben indicar el nivel por afirmación y listar explícitamente los límites no verificados
(ver el informe de análisis de modo ap para el estilo aplicado).

## 5. Canal de verificación en dispositivo (especificidades del a6000)

La cámara de fábrica **no tiene ADB por defecto ni root**; el firmware es Android
2.3.7 (API 10) sobre dalvik antiguo. Consecuencias aprendidas en este proyecto:

- Los logs de negocio no pueden ir de forma confiable a logcat ni a archivos — el canal operativo es un
  **buffer circular en memoria servido por HTTP en el puerto 8099** dentro de la app
  (modelado a partir del StringBuffer Logger de OpenMemories-Tweak). El logging en archivos falló silenciosamente en las cuatro rutas intentadas en esta cámara.
- Recuperación: `curl http://<camera-ip>:8099/` desde una PC en la misma red,
  mientras la app está activa. Un reinicio de la cámara destruye el buffer.
- El dalvik antiguo rechaza métodos `static synchronized` en dexopt
  (`INSTALL_FAILED_DEXOPT`); el smali escrito a mano también debe respetar
  los límites de `const/16` con signo de 16 bits y la escritura int/ref de registros — **los escaneos de índice de registro no pueden detectar confusión de tipos; solo el dexopt en el dispositivo (o una comprobación completa de flujo de tipos) lo detecta**. Presupuesto un intento de instalación por hipótesis; las instalaciones tardan ~100–130 s por USB redirigido.
- La instalación de APK en la cámara se realiza con `adb install <apk>` (adb de red cuando está habilitado) o PMCA-RE; desinstalación a través de la Administración de Aplicaciones de la cámara cuando las firmas difieren.

## 6. Reproduciendo el análisis del APK 4.30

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

APKs de referencia citados por los informes:
`camera-patches/SmartRemote-a6000-original-v4.30.apk` (original),
`camera-patches/SonyLiveMonitor-a6000-avcontent.apk` (base avContent),
`camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` (compilación del parche actual).
