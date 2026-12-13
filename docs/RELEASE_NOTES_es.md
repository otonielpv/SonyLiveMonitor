# Notas de la version

[English](RELEASE_NOTES.md) · [中文](RELEASE_NOTES_zh.md)

## v0.13

**Nuevo**

- HUD de Android: la linea del WiFi ahora muestra el canal de la camara y cuantas
  redes vecinas lo pisan, p. ej. `wifi -52 dBm (good) | ch 6 (3 nearby) | link 65 Mbps`.
  La a6000 elige el canal 1, 6 u 11 al azar cada vez que arranca su hotspot, asi que
  si te toca uno saturado, vuelve a abrir SonyLiveMonitor en la camara para pillar
  otro (#5). El conteo de redes vecinas usa el ultimo escaneo WiFi del movil y
  necesita el permiso de ubicacion (el mismo que usa la geolocalizacion); sin el
  solo se muestra el canal. iOS no expone esta informacion.
- El proyecto aparece listado en la pagina de Projects de PMCA-RE RELOADED (#4).

**Descargas**

- `SonyLiveMonitor-Installer-v0.13-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.13-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.13-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.13.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.13-unsigned.ipa` — iOS/iPadOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony.

## v0.12

**Corregido**

- Android: la UI ya no se esconde detras del recorte de la camara ni de la barra
  de navegacion en dispositivos edge-to-edge (Android 15+). En la galeria, los
  botones de accion y el dialogo de descarga se mantienen fuera de las barras del
  sistema, y las miniaturas se ajustan al ancho util (#2, gracias @KennyMusterer
  en #3).
- Liveview de Android: el HUD, el medidor de exposicion, el encuadre de video y el
  disparador arrastrable respetan el recorte de pantalla. Las barras del sistema
  siguen ocultas en modo inmersivo, asi que no se reservan margenes permanentes
  para ellas.

**Descargas**

- `SonyLiveMonitor-Installer-v0.12-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.12-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.12-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.12.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.12-unsigned.ipa` — iOS/iPadOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony.

## v0.11

**Nuevo**

- Se añadio una fuente de video seleccionable `Video: HDMI`. Android acepta
  capturadoras HDMI-to-UVC estandar por USB-OTG; los iPad con USB-C usan el soporte
  de camara externa de AVFoundation. El iPhone queda excluido a proposito.
- El HDMI aporta la imagen de baja latencia mientras el WiFi de Sony sigue
  disponible en paralelo para controles de exposicion, enfoque tactil, eventos de
  disparo y acceso a la tarjeta.
- La ruta HDMI conserva solo el frame mas reciente y mantiene el procesado existente
  de rotacion, espejo, cuadricula, medidor de exposicion, focus peaking y HUD.

**Corregido y compatibilidad**

- Se añadio el control de rafaga/Drive que faltaba y se cancela el enfoque tactil
  antes de cambiar ajustes, con reintentos acotados para el `Not Available Now`
  transitorio de Sony.
- Drive ahora sigue el formato de API basado en objetos de Sony, lo que lo activa en
  modelos compatibles como la A6300. La A6000 recibe una explicacion especifica de
  incompatibilidad, mientras que otros modelos reciben un mensaje preciso del
  modo/estado actual cuando Sony lo rechaza.
- La deteccion del modelo de camara ahora tambien se ejecuta cuando responde la
  direccion habitual de la A6000, de modo que los mensajes de compatibilidad por
  modelo no dependan de una conexion directa fallida.
- Las listas de capacidades siguen siendo fail-open: las apps de camara Sony
  parcheadas pueden usar comandos que funcionan aunque no aparezcan en
  `getAvailableApiList`.

**Limitaciones importantes de la A6000**

- El video por cable requiere la salida micro-HDMI de la camara, una tarjeta de
  captura HDMI y USB OTG/USB-C en el movil. El puerto Multi/Micro USB de la camara
  no es una fuente de video.
- El HDMI aporta solo frames de previsualizacion. El control de la camara sigue por
  WiFi de Sony, y el iPhone queda excluido porque esta ruta de entrada UVC no esta
  disponible alli.
- La API de la A6000 no expone una ruta de video descargable, asi que los videos
  grabados en la camara no se pueden guardar en la app movil ni descargar con ella.
- El enfoque tactil remoto no esta disponible mientras la A6000 esta en modo video/
  grabando; usa los ajustes de autofocus de video de la camara, como AF-C.
- La A6000 no expone el control remoto de rafaga/Drive. La app ahora lo explica
  directamente en vez de mostrar el error generico `Not Available Now` de Sony.

**Descargas**

- `SonyLiveMonitor-Installer-v0.11-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.11-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.11-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.11.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.11-unsigned.ipa` — iOS/iPadOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony.

## v0.10

**Nuevo**

- **Metadatos GPS opcionales para descargas de JPEG original y Sony ARW** en
  Android e iOS. Activa `Location` antes de disparar; la app mantiene un historial
  privado de ubicaciones y lo empareja con la hora de captura de la camara.
- Un unico listener de `getEvent(true)` de Sony detecta ahora los disparos fisicos
  y desde la app (`StillCapturing`/`StillSaving`) y congela la ultima ubicacion del
  movil en ese instante. El mismo flujo de eventos actualiza ISO, velocidad,
  apertura, enfoque, flash, temporizador, balance de blancos, compensacion de
  exposicion, modo y zoom, sin el sondeo de la camara de una vez por segundo de
  antes.
- Los datos de imagen JPEG se copian sin reescalar ni recomprimir. Los ficheros ARW
  reciben un IFD GPS estandar mientras cada byte original del payload RAW queda
  intacto.
- Las descargas usan ficheros temporales y solo se publican cuando la escritura de
  metadatos tiene exito. Una foto sin ubicacion correspondiente se guarda sin
  cambios y con un aviso.

**Compatibilidad y validacion**

- Las horas de captura se emparejan dentro de una ventana de cinco minutos. El
  matcher tambien maneja camaras Sony antiguas que etiquetan la hora local del reloj
  como UTC, evitando resultados incorrectos cuando camara y movil muestran la misma
  hora.
- Validado de extremo a extremo en una Sony a6000 real con fotos tomadas tanto con
  el obturador fisico como con el de la app. Los JPEG a resolucion completa de
  6000 x 4000 conservaron sus datos de imagen comprimidos originales, y los pares
  JPEG/ARW correspondientes recibieron las mismas coordenadas GPS estandar sin
  alterar el payload de imagen RAW.

**Privacidad y alcance**

- La ubicacion es opcional y solo se pide cuando el usuario activa la funcion.
- El seguimiento se detiene cuando la app deja de estar en uso. Las muestras de mas
  de 24 horas se descartan y nunca salen del movil.
- Los ficheros de la tarjeta de la camara son de solo lectura y nunca se geolocalizan
  en su sitio.

**Notas**

- Activa `Location` antes de hacer la foto y manten disponibles los servicios de
  ubicacion del movil. Las fotos existentes solo se pueden emparejar si su hora de
  captura cae dentro del historial de ubicaciones registrado por la app.
- Los metadatos GPS guardan coordenadas (y altitud/hora cuando esta disponible),
  no un nombre de lugar legible. Aplicaciones como Lightroom pueden mostrar esas
  coordenadas o hacer geocodificacion inversa.
- El APK de camara parcheado no cambia. Los instaladores se republican para que
  todos los recursos descargables sigan disponibles juntos bajo la misma release.

**Descargas**

- `SonyLiveMonitor-Installer-v0.10-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.10-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.10-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.10.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.10-unsigned.ipa` — iOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony.

## v0.9

**Corregido**

- **Sesiones largas estables en iOS** — los frames del liveview y los chunks HTTP
  ahora liberan de forma continua los objetos temporales de Foundation, UIKit e
  ImageIO en vez de retenerlos durante toda la vida del hilo de monitorizacion. Las
  actualizaciones de los medidores se agrupan con las de video, de modo que una
  ralentizacion puntual de la UI no puede construir una cola.
- **Parada y reanudacion seguras en Android e iOS** — cada ejecucion del monitor
  tiene una generacion unica y posee un stream rastreado explicitamente. Ir al
  fondo, abrir la galeria de la tarjeta de la camara o volver rapido ya no puede
  dejar un socket antiguo y un hilo de renderizado ejecutandose junto a la nueva
  sesion.
- **Focus peaking mas barato** — iOS reutiliza ahora sus buffers Sobel de resolucion
  completa y usa gradientes de 32 bits; Android usa buffers compactos de luminancia
  y gradiente. Ambas plataformas muestrean el peaking a unos 8 fps mientras el
  liveview mantiene su framerate normal, reduciendo la presion de asignaciones, el
  ancho de banda de memoria y el calor.
- **Parser de stream mas rapido en iOS** — los datos HTTP fragmentados se añaden
  directamente desde el buffer del socket, evitando una asignacion temporal de
  `Data` extra por cada chunk.

**Notas**

- La cuadricula y el medidor de exposicion siguen disponibles con la misma calidad.
  El focus peaking sigue ejecutandose a resolucion completa de imagen; solo cambio
  su cadencia de refresco.
- El APK de camara parcheado no cambia. Los instaladores se republican para que
  todos los recursos descargables sigan disponibles juntos bajo la misma release.

**Descargas**

- `SonyLiveMonitor-Installer-v0.9-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.9-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.9-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.9.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.9-unsigned.ipa` — iOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony.

## v0.8

**Nuevo**

- **Instalador de escritorio de un clic para Windows, macOS y Linux** — parchear la
  camara ya no necesita linea de comandos, Python, PMCA-RE ni ADB. Conecta la
  camara en modo *Mass Storage*, pulsa **Install on camera**, listo. El instalador
  detecta la camara, muestra el modelo y gestiona todo el proceso, incluido el
  reinicio en modo de instalacion de apps.
- **Deshacer con un boton** — el instalador trae el *Smart Remote Control* original
  de Sony (v4.30) y lo reinstala con **Restore original**. Funciona sin conexion y
  no necesita backup propio. La app parcheada usa otro nombre de paquete, asi que
  ambas apps conviven en la camara y eliges cual abrir.
- **Actualizacion in situ** — ejecutar un instalador mas nuevo sobre una instalacion
  existente simplemente la sustituye. El boton pone *Update / reinstall* cuando la
  app ya esta en la camara.
- **Backup ADB opcional** — una casilla sigue guardando el APK de *tu* camara a
  disco, descubriendo por si sola la IP de la camara en la red.
- **README en ingles y una nueva guia de instalacion rapida**
  ([`docs/installer-guide.md`](getting-started/installer-guide.md)). El README en
  espanol se mudo a `README_es.md`; la guia manual paso a paso no cambia y sigue
  siendo la referencia si algo falla.

**Notas**

- Validado de extremo a extremo en una a6000 real: deteccion, instalacion y
  restauracion.
- Los nombres de fichero del instalador llevan ahora la version (por ejemplo
  `SonyLiveMonitor-Installer-v0.8-windows.exe`), que es siempre la version de la
  app de camara que instalan.
- El instalador es autocontenido: lleva los APK de camara dentro y funciona sin
  conexion a internet. Usa el instalador de la misma release que la app del movil.
- Los binarios no estan firmados con codigo. Windows SmartScreen muestra un aviso
  (*More info → Run anyway*); en macOS usa click derecho → *Abrir* la primera vez.
  En Linux, primero `chmod +x`, y el acceso USB puede necesitar `sudo` o una regla
  udev.
- Las apps del movil no cambian en esta release.

**Descargas**

- `SonyLiveMonitor-Installer-v0.8-windows.exe` — instalador de escritorio (Windows).
- `SonyLiveMonitor-Installer-v0.8-macos.dmg` — instalador de escritorio (macOS).
- `SonyLiveMonitor-Installer-v0.8-linux` — instalador de escritorio (Linux).
- `SonyLiveMonitor-v0.8.apk` — app Android para el movil.
- `SonyLiveMonitor-v0.8-unsigned.ipa` — iOS, sideload con AltStore.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada,
  instalada por ti por el instalador (**no** la instales en el movil).
- `SmartRemote-a6000-original-v4.30.apk` — app de camara original de Sony, para
  restaurar a mano si alguna vez lo necesitas.

## v0.7

**Nuevo**

- **Vista espejo en Android e iOS** — el monitor en vivo ahora se puede voltear
  horizontalmente para uso selfie/vlogging. Solo afecta a la previsualizacion del
  movil, no a la grabacion de la camara. El focus peaking sigue la imagen espejada
  y las coordenadas del enfoque tactil siguen siendo precisas en cada rotacion de
  pantalla.
- **Controles por pestanas escalables** — el panel se divide en los grupos *Camera*,
  *View* y *App* en lugar de mostrar todos los controles a la vez. La pestana
  seleccionada se recuerda y el layout sigue adaptandose entre vertical y
  horizontal.
- **Diseno de controles moderno** — tarjetas compactas redondeadas, un selector de
  pestanas segmentado, estados activos verdes claros y un disparador flotante
  circular sustituyen a los botones de plataforma antiguos. Cada pestana reserva el
  mismo tamano de panel, asi que cambiar de grupo ya no redimensiona la imagen del
  liveview.

**Notas**

- El modo espejo y la pestana de controles seleccionada se persisten de forma
  independiente en cada dispositivo.
- Esta actualizacion solo cambia las apps Android e iOS del movil. El APK de camara
  parcheado usado para navegar la tarjeta y el soporte RAW no cambia.

**Descargas**

- `SonyLiveMonitor-v0.7.apk` — app Android para el movil.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (instalar en la **camara** con PMCA-RE, no en el movil).
- `SonyLiveMonitor-v0.7-unsigned.ipa` — iOS, sideload con AltStore.

Consulta la [guia de instalacion](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md).

---

## v0.6

**Mejorado**

- **Focus peaking mas nitido en Android e iOS** — el resaltado de bordes es ahora
  una linea fina de ~1px, mas cercana al peaking de la propia camara, en lugar de
  una banda gruesa. La deteccion de bordes corre a resolucion completa y conserva
  solo la cresta de cada borde (supresion de no-maximos), asi que las transiciones
  suaves y desenfocadas entre areas de distinto color dejan de marcarse. El
  resultado es mas preciso y menos ruidoso.

**Notas**

- Los umbrales de sensibilidad se recalibraron para el procesado a resolucion
  completa; los niveles bajo/medio/alto se comportan como antes pero son mas
  selectivos a la hora de contar un borde como enfocado.
- Esta actualizacion solo cambia las apps Android e iOS del movil. El APK de camara
  parcheado usado para navegar la tarjeta y el soporte RAW no cambia.

**Descargas**

- `SonyLiveMonitor-v0.6.apk` — app Android para el movil.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (instalar en la **camara** con PMCA-RE, no en el movil).
- `SonyLiveMonitor-v0.6-unsigned.ipa` — iOS, sideload con AltStore.

Consulta la [guia de instalacion](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md).

---

## v0.5

**Nuevo**

- **Borrar desde la tarjeta de la camara en Android e iOS** — selecciona una o mas
  fotos en *Camera card*, o abre una foto individual, y borrala permanentemente
  tras una confirmacion explicita. El boton solo se muestra cuando la camara
  informa de soporte de `deleteContent`.

**Notas**

- Borrar una foto elimina sus ficheros asociados de la tarjeta de la camara y no se
  puede deshacer. Los ficheros protegidos que la camara se niega a borrar permanecen
  en la tarjeta.
- Esta actualizacion solo cambia las apps Android e iOS del movil. El APK de camara
  parcheado usado para navegar la tarjeta y el soporte RAW no cambia.

**Descargas**

- `SonyLiveMonitor-v0.5.apk` — app Android para el movil.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios (instalar en la **camara** con PMCA-RE, no en el movil).
- `SonyLiveMonitor-v0.5-unsigned.ipa` — iOS, sideload con AltStore.

Consulta la [guia de instalacion](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md).

---

## v0.4

**Nuevo**

- **Focus peaking en Android e iOS** — el resaltado de bordes se calcula a partir
  de los frames del liveview enteramente en el movil, asi que tambien funciona con
  objetivos manuales vintage y no requiere parchear mas la app de camara. El control
  ofrece superposiciones roja, amarilla y blanca mas sensibilidad baja, media y
  alta.
- Los ajustes de peaking se recuerdan de forma independiente en cada dispositivo.
  El procesado se hace sobre una mascara de resolucion reducida y con limite de
  frecuencia para preservar la estrategia de renderizado de baja latencia con el
  frame mas reciente.
**Corregido**

- **Paneo del visor de fotos en Android e iOS** — arrastrar una imagen con zoom
  sigue ahora el dedo a la velocidad esperada y se detiene en los bordes reales de
  la imagen en vez de sentirse amortiguado o dejar que la foto se salga de pantalla.
- Android usa ahora una matriz de imagen para el zoom por pellizco, manteniendo
  estable el punto bajo los dedos y evitando tirones de gesto en dispositivos como
  el Oppo A5.

**Notas**

- El focus peaking corre enteramente en la app del movil. Funciona con la app de
  camara Smart Remote de fabrica y no requiere reinstalar ni actualizar el APK de
  camara parcheado.

**Descargas**

- `SonyLiveMonitor-v0.4.apk` — app Android para el movil.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  sin cambios para navegacion de tarjeta/soporte RAW (instalar en la **camara** con
  PMCA-RE, no en el movil).
- `SonyLiveMonitor-v0.4-unsigned.ipa` — iOS, sideload con AltStore.

Consulta la [guia de instalacion](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md).

---

## v0.3

**Nuevo**

- **Monitor de salud del enlace en el HUD** — una segunda linea del HUD te dice si
  los fps bajos los causa el enlace WiFi o la camara, con codigo de color (verde /
  ambar / rojo). En Android muestra el RSSI del WiFi (dBm) y la velocidad del
  enlace; en iOS (donde Apple bloquea el RSSI) muestra una estimacion de salud del
  enlace a partir de huecos entre frames y drops.
- **Diagnostico de camara** — un boton *Diagnostics* genera un informe compartible
  de lo que soporta la camara conectada, en Android e iOS. Util para testers con
  modelos no verificados.
- **Deteccion de capacidades de la camara** — la app lee la API disponible de la
  camara y oculta los controles que el cuerpo realmente no soporta, asi se comporta
  mejor entre distintos modelos Sony (a6000, a6300, ...).

**Corregido**

- **Regresion de la a6000** en la que el zoom, el enfoque tactil y el boton
  *Camera card* podian desaparecer: la a6000 informa de una lista de API incompleta,
  asi que esos metodos ahora siempre se asumen disponibles (cada uno ya falla de
  forma segura por su cuenta).

**Notas**

- El boton *Camera card* aparece en todas las camaras, pero navegar la tarjeta SD y
  descargar RAW solo funciona si se usa la app de camara parcheada
  (`SonyLiveMonitor-a6000-avcontent.apk`, instalada en la camara via PMCA-RE). El
  zoom y el enfoque tactil funcionan tambien con el Smart Remote de fabrica.

**Descargas**

- `SonyLiveMonitor-v0.3.apk` — app Android para el movil.
- `SonyLiveMonitor-a6000-avcontent-ONLY-FOR-CAMERA.apk` — app de camara parcheada
  (instalar en la **camara** con PMCA-RE, no en el movil).
- `SonyLiveMonitor-v0.3-unsigned.ipa` — iOS, sideload con AltStore.

Consulta la [guia de instalacion](https://github.com/otonielpv/SonyLiveMonitor/blob/main/docs/getting-started/a6000-live-monitor-guide.md).

---

## v0.2

**Nuevo**

- **Galeria de la tarjeta de la camara** — navega la tarjeta SD de la camara desde
  la app (incluidas fotos tomadas con el obturador fisico), con visor a pantalla
  completa (pellizco para zoom, deslizar entre fotos).
- **Descarga JPEG / RAW al movil** — seleccion simple o multiple, con un dialogo de
  progreso centrado que bloquea la pantalla hasta terminar.
- **Paridad iOS** — todo el flujo de galeria + descarga portado a la app iOS.

**Requiere** la app de camara parcheada (`avContent` activado) para las funciones
de galeria/RAW.

---

## v0.1

- Primera release: monitor inalambrico de liveview de baja latencia para la Sony
  a6000 (Android + iOS), con HUD, cuadriculas, medidor de exposicion, controles de
  camara, enfoque tactil, zoom motorizado y un disparador flotante arrastrable.
