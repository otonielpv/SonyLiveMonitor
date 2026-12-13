# Sony a6000 — Live Monitor inalámbrico: instalación rápida

[English](installer-guide.md) · [中文](installer-guide_zh.md)

**Convierte tu Sony a6000 en un monitor inalámbrico en pocos minutos.** Conecta la cámara, pulsa un botón y listo. Sin línea de comandos, sin Python, sin configurar PMCA-RE.

Este es el camino fácil. Si prefieres hacer cada paso a mano —o algo aquí falla—, consulta la [guía manual](a6000-live-monitor-guide.md).

> ⚠️ **No es un método oficial de Sony.** Esto reemplaza una app interna de la cámara mediante herramientas de ingeniería inversa. Es reversible: el instalador incluye la app original de Sony y puede volver a ponerla con un solo botón. Hazlo bajo tu propio riesgo.

---

## Lo que necesitas

- Una **Sony a6000** (ILCE-6000) con *Smart Remote Control* instalado.
- Un ordenador con **Windows, macOS o Linux**.
- Un **cable USB de datos** — muchos cables baratos solo llevan corriente y no funcionarán.
- Un **teléfono Android o un iPhone** para la propia app de monitor.

**No** necesitas Python, PMCA-RE, ADB ni OpenMemories: Tweak. El instalador lo lleva todo dentro.

---

## Paso 1 — Descargar el instalador

Desde la [página de Releases](https://github.com/otonielpv/SonyLiveMonitor/releases/latest):

| Sistema | Archivo |
|---|---|
| Windows | `SonyLiveMonitor-Installer-vX.Y-windows.exe` |
| macOS | `SonyLiveMonitor-Installer-vX.Y-macos.dmg` |
| Linux | `SonyLiveMonitor-Installer-vX.Y-linux` |

El `vX.Y` del nombre del archivo es **la versión de la app de cámara que instala**, por lo que siempre coincide con la app de teléfono publicada junto a ella en el mismo release.

Aprovecha para descargar también la app de teléfono desde la misma página:

- **Android:** `SonyLiveMonitor-vX.Y.apk`
- **iOS:** compílala desde el código fuente en Xcode o instala el IPA sin firmar con AltStore (sideload).

> **Ojo con los dos APK.** `SonyLiveMonitor-vX.Y.apk` va en tu **teléfono**. El que lleva `avcontent` en el nombre es para la **cámara** y el instalador se encarga de él: nunca tendrás que instalarlo a mano.

### Notas sobre la primera ejecución

- **Windows:** SmartScreen puede advertir de que la app no se reconoce — el binario no está firmado con un certificado de código. Elige *More info → Run anyway* (Más información → Ejecutar de todos modos).
- **macOS:** la primera vez, haz clic derecho sobre la app → **Open** (Abrir) (no está firmada con una cuenta de desarrollador de Apple).
- **Linux:** primero hazlo ejecutable y puede que necesites `sudo` para acceder al USB:

  ```
  chmod +x SonyLiveMonitor-Installer-*-linux
  ./SonyLiveMonitor-Installer-*-linux
  ```

---

## Paso 2 — Conectar la cámara

1. **Enciende** la cámara, con la batería cargada y una tarjeta SD insertada.
2. Configura **MENU → Setup → USB Connection → Mass Storage** (MENÚ → Configuración → Conexión USB → Almacenamiento masivo).
3. Conéctala con el cable USB **de datos**.
4. Cierra cualquier programa que pueda apoderarse de la cámara: Imaging Edge, PlayMemories, Photos, Dropbox, Google Drive.

También conviene configurar **MENU → Setup → Power Save Start Time → 30 min** (MENÚ → Configuración → Inicio del ahorro de energía → 30 min), para que la cámara no se duerma a mitad de la instalación.

---

## Paso 3 — Instalar

Abre el instalador. Busca la cámara por su cuenta y, cuando la encuentra, muestra el modelo.

```
┌──────────────────────────────────────────┐
│  Sony Live Monitor                       │
│  Install the patched Smart Remote…       │
│                                          │
│  ● Camera detected: ILCE-6000            │
│    Ready to install.       [Search again]│
│                                          │
│  ▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░                   │
│                                          │
│  [ Install on camera ]  [Restore original]│
└──────────────────────────────────────────┘
```

Pulsa **Install on camera** (Instalar en la cámara) y confirma. A mitad del proceso la cámara se desconectará y volverá a conectarse por sí sola — es normal, no la desenchufes.

Cuando termine: **reinicia la cámara** y abre **Applications → SonyLiveMonitor** (Aplicaciones → SonyLiveMonitor).

---

## Paso 4 — Conectar tu teléfono

La app de la cámara crea un punto de acceso Wi-Fi llamado `DIRECT-xxxx:ILCE-6000`.

**Android** — instala `SonyLiveMonitor-vX.Y.apk`, ábrelo y toca **Connect** (Conectar). Se unirá al Wi-Fi de la cámara e iniciará la vista en vivo, y después se reconectará por sí solo.

**iOS** — iOS no puede unirse a una red mediante programación, así que hazlo a mano una vez: **Settings → Wi-Fi → `DIRECT-xxxx:ILCE-6000`** (Ajustes → Wi-Fi → `DIRECT-xxxx:ILCE-6000`), con la contraseña que se muestra en la cámara. Después vuelve a la app y permite el permiso **Local Network** (Red local) la primera vez, o no podrás acceder a la cámara.

Eso es todo — ya tienes la vista en vivo en tu teléfono, y sigue funcionando mientras la cámara graba vídeo.

---

## Actualizar a una versión más reciente

Cuando salga un nuevo release, descarga el instalador nuevo y ejecútalo exactamente igual que antes. El botón pondrá **Update / reinstall** (Actualizar / reinstalar), porque el instalador detecta que la app ya está en la cámara.

Instalar encima es la forma habitual de actualizar — la versión nueva simplemente sustituye a la anterior. Tus fotos, los ajustes de la cámara y la app de teléfono no se ven afectados. No hace falta desinstalar nada antes ni restaurar la app original en el proceso.

Recuerda actualizar también la **app de teléfono** (`SonyLiveMonitor-vX.Y.apk` del mismo release), ya que ambas trabajan juntas.

> **Usa siempre el instalador del mismo release que la app.** Cada instalador lleva dentro su propia copia de la app de cámara, así que un instalador antiguo instalará una app antigua. Descargar el instalador más reciente es lo que te da la app más reciente.
>
> La cámara informa de que la app es la versión `4.30` sea cual sea el release que tengas — la app parcheada hereda ese número de Sony. Por tanto, el instalador no puede decirte si la copia de tu cámara es más antigua o más reciente que la que él lleva. Si tienes dudas, instala sin más: es inofensivo.

---

## Volver atrás

Pulsa **Restore original** (Restaurar el original). El instalador incluye el *Smart Remote Control* original de Sony (v4.30), así que esto funciona sin conexión y sin necesidad de que hagas tu propia copia de seguridad.

La app parcheada usa un nombre de paquete distinto (`mod.sony.imaging.app.srctrl` en lugar de `com.sony.imaging.app.srctrl`), por lo que **ambas apps conviven** en la cámara. Restaurar no desinstala nada — simplemente eliges cuál abrir en el menú *Applications* (Aplicaciones).

### Conservar una copia de tu propia app (opcional)

La casilla **Back up via ADB** (Copiar por ADB) guarda el APK de *tu* cámara en el disco. Ya no es imprescindible, pero sigue ahí por si tu cámara ejecuta una versión distinta de la 4.30 y quieres conservarla tal cual.

Necesita ADB activado en la cámara, lo cual es un paso manual: instala *OpenMemories: Tweak* y ve a **Applications → OpenMemories: Tweak → Developer → Enable Wi-Fi + Enable ADB** (Aplicaciones → OpenMemories: Tweak → Desarrollador → Activar Wi-Fi + Activar ADB), y conecta tu ordenador al Wi-Fi de la cámara. A partir de ahí, el instalador encuentra la cámara y extrae el APK por sí mismo.

---

## Si algo sale mal

Abre **▸ Show details** (Mostrar detalles) en el instalador — ahí está el registro completo, y es lo primero que conviene mirar.

**“No camera detected” (No se detecta ninguna cámara)** — es el problema más común y casi siempre se debe al cable o al modo USB. Comprueba que **USB Connection** (Conexión USB) esté realmente en *Mass Storage* (Almacenamiento masivo), prueba otro puerto USB y, si tienes otro cable, pruébalo también: los cables que solo cargan son muy comunes y son idénticos a simple vista. Si sigue sin aparecer, desenchúfala, apaga y enciende la cámara y vuelve a conectarla.

**Encuentra la cámara pero falla la instalación** — cierra Imaging Edge / PlayMemories y cualquier app de fotos o de nube, y luego desenchufa y reconecta la cámara. Puede que otro programa del ordenador se haya apoderado del dispositivo.

**“The camera did not reconnect in time” (La cámara no se reconectó a tiempo)** — la cámara se reinicia en modo de instalación a mitad del proceso y eso a veces tarda. Desenchúfala, vuélvela a enchufar y pulsa **Install on camera** (Instalar en la cámara) otra vez.

**“No USB driver available (libusb not found)” (No hay controlador USB disponible, no se encuentra libusb)** — solo es de esperar en Linux (`sudo apt install libusb-1.0-0`) o macOS (`brew install libusb`). En Windows, conectar en modo *Mass Storage* (Almacenamiento masivo) evita por completo necesitarlo.

**La app de la cámara muestra un icono equivocado o no funciona nada** — pulsa **Restore original** (Restaurar el original) e inténtalo de nuevo.

---

## Avanzado: línea de comandos

El mismo ejecutable funciona sin interfaz, lo cual resulta útil para scripts o depuración:

| Opción | Qué hace |
|---|---|
| `--console` | Usa modo de texto en lugar de la ventana |
| `--restore` | Reinstala el Smart Remote original de Sony |
| `-y` | Omite el aviso de confirmación |
| `--selftest` | Comprueba que los APK incluidos y PMCA-RE estén presentes |

---

*SonyLiveMonitor es un proyecto independiente y no está afiliado ni respaldado por Sony. «Sony» y «a6000» son marcas registradas de sus respectivos propietarios. El instalador se basa en [PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE) (MIT), de ma1co, que es quien lleva a cabo la comunicación real con la cámara.*
