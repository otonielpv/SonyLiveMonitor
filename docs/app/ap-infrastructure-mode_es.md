# Soporte de modo AP / infraestructura en el lado del teléfono (router de terceros con DHCP)

[English](ap-infrastructure-mode.md) · [中文](ap-infrastructure-mode_zh.md)

## Problema

En modo Wi-Fi Direct la cámara usa `192.168.122.1`. Cuando la cámara se une a un router de terceros y recibe una dirección distinta mediante DHCP, la respuesta SSDP (IP de origen UDP) ya contiene la nueva dirección, pero el XML de descripción del lado de la cámara puede seguir anunciando `192.168.122.1` en `X_ScalarWebAPI_ActionList_URL`, y `startLiveview` también puede devolver una URL de stream construida a partir de la IP antigua. El teléfono descubre la cámara pero sigue enviando peticiones a la dirección obsoleta, y el liveview falla.

## Cambios en el lado del teléfono

- Android: `CameraHostRewriter.kt` es una utilidad JVM pura.
  - `hostOf(url)` extrae el host de la URL.
  - `preferredHost(sourceIp, endpoint)` prefiere la IP de origen UDP del SSDP y recurre al host del `cameraEndpoint` actual como alternativa.
  - `rewriteHost(url, actualHost)` reemplaza únicamente el host cuando el host de la URL es `192.168.122.1` y `actualHost` es una dirección distinta. Conserva esquema, puerto, ruta, query y fragmento, y se manejan los literales IPv6 entre corchetes. Cualquier otra URL se devuelve sin cambios.
- Android `SonyCamera.kt`: `discover()` registra la IP de origen del datagrama de respuesta SSDP; `parseDescription()` reescribe primero la URL del LOCATION y luego la URL del ActionList del XML de descripción, y almacena `cameraEndpoint` / `avContentEndpoint` / `cameraHost`; `startLiveview()` reescribe la URL del stream devuelta usando `cameraHost` (o el host del endpoint actual); `locate()` restablece el host en caché en cada descubrimiento para que una dirección DHCP anterior no se filtre en una sesión P2P posterior. El informe de diagnóstico ahora incluye una línea `Camera host`.
- Android `LiveviewStream.kt` / `MainActivity.kt`: pasan `SonyCamera.cameraHost` al crear el stream como una segunda corrección defensiva.
- iOS: `SonyCamera.swift` añade el `CameraHostRewriter` equivalente, estado de endpoint/host/modelo seguro para hilos, descubrimiento SSDP M-SEARCH mediante un socket UDP BSD, análisis del XML de descripción y la misma reescritura de host. `call()` ahora usa por defecto el endpoint actual en lugar de una constante de tiempo de compilación, y se añade `locate()`. `startLiveview()` reescribe la URL devuelta.
- iOS `MonitorViewModel.swift`: llama a `locate()` antes de iniciar el liveview, hace el descubrimiento antes del control HDMI y pasa `SonyCamera.cameraHost` a `LiveviewStream`. `LiveviewStream.swift` aplica la misma corrección defensiva en su inicializador.
- El flujo P2P legado no cambia: cuando la IP de origen UDP o el host de la URL siguen siendo `192.168.122.1`, la condición de reescritura es falsa y las URL permanecen intactas.

## Uso

1. En la cámara, entra en **Ctrl w/ Smartphone** y únete al router objetivo mediante WPS. El teléfono debe estar en la misma red. En Android, usa el botón **Connect** para vincular el proceso a la red si es necesario; en iOS, únete a la misma Wi-Fi en los ajustes del sistema y concede el permiso de red local.
2. Cuando arranque la app de cámara parcheada, elige **Keep current Wi-Fi (STA)** en el diálogo `Network mode`. La app no reiniciará Wi-Fi Direct; seguirá usando el AP actual.
3. Abre la app del teléfono. El `locate()` de Android primero hace ping al endpoint existente y después realiza un breve descubrimiento SSDP; iOS ejecuta `locate()` al inicio de cada bucle de monitorización. Tras un descubrimiento exitoso, tanto la API de control como el liveview usan la dirección DHCP.
4. **Diag** muestra `Camera endpoint` / `Camera host` para que puedas confirmar que se está usando la nueva IP.

## Verificación

- Tests JVM de Android:
  `cd android && ./gradlew testDebugUnitTest --tests '*CameraHostRewriterTest'`
  La cobertura incluye la preservación de puerto/ruta/query, URL sin cambios que ya usan la dirección real, hosts no relacionados, prioridad de la IP de origen, alternativa al endpoint, ausencia de reescritura desde una IP de origen legada y corchetes IPv6.
- iOS: el proyecto de Xcode no tiene target de XCTest. `CameraHostRewriter` es un enum de Foundation puro y puede revisarse en Xcode o validarse con un script temporal de XCTest/swift usando los mismos casos.
- Toolchain local usado para los tests JVM de Android: JDK 17, Android SDK 36, Gradle 8.14.3. Comando:
  `gradle :app:testDebugUnitTest --tests "com.otoniel.sonylivemonitor.CameraHostRewriterTest" --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" --console=plain`
  Resultado: `BUILD SUCCESSFUL`.
- No se ejecutaron tests unitarios de iOS porque no hay target de XCTest ni toolchain de Xcode disponible; los cambios de iOS se revisaron solo a nivel de código fuente.

## Limitaciones

- El SSDP debe llegar al teléfono: el router tiene que permitir el multicast UDP `239.255.255.250:1900` en la misma subred. El aislamiento AP/cliente bloqueará el descubrimiento.
- La URL del LOCATION y el XML de descripción deben ser accesibles por HTTP desde el teléfono. Este cambio solo reescribe hosts; no esquiva autenticación ni firewalls.
- Solo se reemplaza `192.168.122.1`. Si la cámara anuncia otro host incorrecto, este código no lo adivinará ni lo corregirá.
- `cameraHost` proviene de la IP de origen UDP. Con múltiples NIC o NAT, esa dirección debe ser alcanzable desde el teléfono.
- No se añade normalización para diferencias de formato de respuesta fuera de `startLiveviewWithSize`; si la cámara devuelve un objeto en lugar de una cadena de URL simple, la ruta de análisis existente sigue aplicándose.
