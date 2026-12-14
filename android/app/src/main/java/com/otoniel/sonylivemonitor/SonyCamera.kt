package com.otoniel.sonylivemonitor

import org.json.JSONArray
import org.json.JSONObject
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.HttpURLConnection
import java.net.InetAddress
import java.net.NetworkInterface
import java.net.SocketTimeoutException
import java.net.URL
import java.util.concurrent.atomic.AtomicInteger

class CameraException(message: String) : Exception(message)

/** Cliente minimo de la Sony Camera Remote API (JSON-RPC sobre HTTP). */
object SonyCamera {

    // Fallback: la IP tipica cuando la camara actua como punto de acceso
    // (a6000 y la mayoria de modelos Sony). El descubrimiento SSDP la
    // sustituye si la camara anuncia otra direccion.
    const val DEFAULT_ENDPOINT = "http://192.168.122.1:8080/sony/camera"
    const val CONTENT_ENDPOINT = "http://192.168.122.1:8080/sony/avContent"

    @Volatile var cameraEndpoint: String = DEFAULT_ENDPOINT
        private set
    @Volatile var avContentEndpoint: String = CONTENT_ENDPOINT
        private set

    /** IP real de la camara aprendida del source IP del UDP de SSDP. Puede ser
     *  null si solo funciono el ping directo; entonces se usa el host del
     *  endpoint. Solo se reescriben hosts legacy (192.168.122.1). */
    @Volatile var cameraHost: String? = null
        private set

    /** Nombre del modelo segun el XML de descripcion SSDP (null sin SSDP). */
    @Volatile var modelName: String? = null
        private set

    /** Metodos que la camara declara en getAvailableApiList. Ojo: la lista
     *  crece tras startRecMode, por eso se refresca tambien en startLiveview. */
    @Volatile private var apiList: Set<String> = emptySet()

    /** Metodos que la a6000 (y modelos similares) NO listan de forma fiable en
     *  getAvailableApiList aunque SI los soportan: la lista depende del estado
     *  de la camara y llega incompleta. Nunca los ocultamos por gating; cada
     *  uno ya falla de forma segura por su cuenta (toast/manejo de error). */
    private val alwaysAssumed = setOf(
        "actZoom", "setTouchAFPosition", "setCameraFunction", "getContentList",
    )

    /** Fail-open: si aun no hay lista (o la llamada fallo), se asume soportado
     *  para no esconder funciones por un fallo transitorio. Ademas, los metodos
     *  de [alwaysAssumed] se asumen siempre soportados. */
    fun supports(method: String): Boolean =
        apiList.isEmpty() || method in alwaysAssumed || method in apiList

    private const val SSDP_ADDR = "239.255.255.250"
    private const val SSDP_PORT = 1900
    private const val SSDP_ST = "urn:schemas-sony-com:service:ScalarWebAPI:1"

    // Las llamadas normales y getEvent(long polling) usan conexiones distintas.
    // El contador debe ser atomico porque ambas pueden ejecutarse en paralelo.
    private val nextId = AtomicInteger(0)
    private val eventConnectionLock = Any()
    private var eventConnection: HttpURLConnection? = null

    fun call(
        endpoint: String, method: String, params: JSONArray = JSONArray(), version: String = "1.0",
        readTimeoutMs: Int = 10_000, eventWait: Boolean = false,
    ): JSONArray {
        val payload = JSONObject()
            .put("method", method)
            .put("params", params)
            .put("id", nextId.incrementAndGet())
            .put("version", version)

        val conn = URL(endpoint).openConnection() as HttpURLConnection
        try {
            if (eventWait) synchronized(eventConnectionLock) { eventConnection = conn }
            conn.requestMethod = "POST"
            conn.connectTimeout = 5000
            conn.readTimeout = readTimeoutMs
            conn.doOutput = true
            conn.outputStream.use { it.write(payload.toString().toByteArray()) }

            val body = conn.inputStream.bufferedReader().readText()
            val json = JSONObject(body)
            if (json.has("error")) {
                val err = json.getJSONArray("error")
                throw CameraException("$method failed: [${err.getInt(0)}] ${err.getString(1)}")
            }
            return json.optJSONArray("result") ?: json.getJSONArray("results")
        } finally {
            if (eventWait) synchronized(eventConnectionLock) {
                if (eventConnection === conn) eventConnection = null
            }
            conn.disconnect()
        }
    }

    /** Despierta getEvent(true) al cerrar una sesion o entrar en la galeria. */
    fun cancelEventWait() {
        synchronized(eventConnectionLock) {
            eventConnection?.disconnect()
            eventConnection = null
        }
    }

    /** IP introducida a mano en modo STA; sobrevive a locate(). */
    @Volatile private var staHost: String? = null

    /**
     * Modo STA: el usuario introduce la IP de la camara en la red local.
     * Con null/vacio se olvida la IP manual y se vuelve a los endpoints P2P.
     */
    fun useStaHost(ip: String?) {
        val host = ip?.let { CameraHostRewriter.plainHost(it) }?.takeIf { it.isNotEmpty() }
        staHost = host
        cameraHost = host
        if (host != null) {
            val h = if (host.contains(':')) "[$host]" else host
            cameraEndpoint = "http://$h:8080/sony/camera"
            avContentEndpoint = "http://$h:8080/sony/avContent"
        } else {
            cameraEndpoint = DEFAULT_ENDPOINT
            avContentEndpoint = CONTENT_ENDPOINT
        }
    }

    /**
     * Confirma que hay una camara accesible. Si el endpoint actual no
     * responde, la busca por SSDP (asi funcionan modelos que no usan la
     * IP tipica de la a6000). Bloqueante: llamar fuera del hilo de UI.
     */
    fun locate(): Boolean {
        // Una sesion anterior pudo dejar un host DHCP; no lo reutilicemos como
        // "real" si esta vez la camara responde por su IP P2P fija. Una IP STA
        // introducida a mano si se conserva.
        cameraHost = staHost
        val directFound = ping()
        // La IP fija de la a6000 suele responder antes de necesitar SSDP. Aun
        // asi hacemos un descubrimiento corto una vez para conocer el modelo.
        val found = if (directFound) {
            if (modelName == null) discover(timeoutMs = 1200)
            true
        } else {
            discover() && ping()
        }
        if (found) refreshCapabilities()
        return found
    }

    private fun ping(): Boolean =
        runCatching { call(cameraEndpoint, "getVersions") }.isSuccess

    private fun refreshCapabilities() {
        runCatching {
            val arr = call(cameraEndpoint, "getAvailableApiList").getJSONArray(0)
            buildSet { for (i in 0 until arr.length()) add(arr.getString(i)) }
        }.onSuccess {
            apiList = it
        }
    }

    /** M-SEARCH SSDP por interfaz: en modo hotspot el telefono no tiene Wi-Fi
     *  conectado y la ruta por defecto es el dato movil, por lo que un socket
     *  comodin nunca alcanzaria a la camara. Enviamos en cada interfaz valida. */
    private fun discover(timeoutMs: Int = 2500): Boolean {
        val msearch = ("M-SEARCH * HTTP/1.1\r\n" +
                "HOST: $SSDP_ADDR:$SSDP_PORT\r\n" +
                "MAN: \"ssdp:discover\"\r\n" +
                "MX: 2\r\n" +
                "ST: $SSDP_ST\r\n\r\n").toByteArray(Charsets.US_ASCII)
        val ifaces = runCatching {
            NetworkInterface.getNetworkInterfaces().asSequence().toList()
        }.getOrDefault(emptyList())
        for (ni in ifaces) {
            val up = runCatching { ni.isUp && !ni.isLoopback }.getOrDefault(false)
            if (!up) continue
            val hasIpv4 = runCatching {
                ni.inetAddresses.asSequence().any { it is java.net.Inet4Address && !it.isLoopbackAddress }
            }.getOrDefault(false)
            if (!hasIpv4) continue
            val name = ni.name.lowercase()
            if (name.startsWith("rmnet") || name.startsWith("ccmni") || name.startsWith("pdp") ||
                name.startsWith("tun") || name.startsWith("usb") || name.startsWith("lo")) continue
            if (discoverOn(ni, msearch, timeoutMs)) return true
        }
        return false
    }

    private fun discoverOn(ni: NetworkInterface, msearch: ByteArray, timeoutMs: Int): Boolean {
        try {
            java.net.MulticastSocket().use { sock ->
                sock.reuseAddress = true
                sock.setNetworkInterface(ni)
                sock.soTimeout = 400
                runCatching {
                    sock.send(DatagramPacket(msearch, msearch.size, InetAddress.getByName(SSDP_ADDR), SSDP_PORT))
                }
                val buf = ByteArray(4096)
                val deadline = System.currentTimeMillis() + timeoutMs
                while (System.currentTimeMillis() < deadline) {
                    val pkt = DatagramPacket(buf, buf.size)
                    try {
                        sock.receive(pkt)
                    } catch (_: SocketTimeoutException) {
                        continue
                    }
                    val resp = String(pkt.data, 0, pkt.length, Charsets.US_ASCII)
                    val location = Regex("(?i)LOCATION:\\s*(\\S+)")
                        .find(resp)?.groupValues?.get(1) ?: continue
                    // El source IP del datagrama es la IP real de la camara
                    // aunque el XML traiga la IP fija del modo P2P.
                    val sourceIp = pkt.address?.hostAddress
                    if (parseDescription(location, sourceIp)) return true
                }
            }
        } catch (_: Exception) {
        }
        return false
    }

    /** Descarga el XML de descripcion UPnP; extrae endpoints y modelo.
     *  [sourceIp] es la IP de origen del datagrama SSDP (prioritaria). */
    private fun parseDescription(locationUrl: String, sourceIp: String? = null): Boolean {
        val xml = try {
            val conn = URL(CameraHostRewriter.rewriteHost(locationUrl, sourceIp)).openConnection() as HttpURLConnection
            try {
                conn.connectTimeout = 3000
                conn.readTimeout = 3000
                conn.inputStream.bufferedReader().readText()
            } finally {
                conn.disconnect()
            }
        } catch (_: Exception) {
            return false
        }
        val declared = Regex("<av:X_ScalarWebAPI_ActionList_URL>(.*?)</av:X_ScalarWebAPI_ActionList_URL>")
            .find(xml)?.groupValues?.get(1)?.trim()?.trimEnd('/') ?: return false
        modelName = Regex("<friendlyName>(.*?)</friendlyName>").find(xml)?.groupValues?.get(1)
        // La camara puede anunciar todavia 192.168.122.1 en el XML; usar la IP
        // del UDP (o, en su defecto, el endpoint ya conocido) sin tocar puerto
        // ni ruta. Si la IP es correcta, rewriteHost no hace nada.
        val actualHost = CameraHostRewriter.preferredHost(sourceIp, cameraEndpoint)
        val base = CameraHostRewriter.rewriteHost(declared, actualHost).trimEnd('/')
        cameraEndpoint = "$base/camera"
        avContentEndpoint = "$base/avContent"
        cameraHost = CameraHostRewriter.hostOf(base) ?: actualHost
        return true
    }

    /**
     * Informe legible para compartir desde la app: con esto un tester con un
     * modelo no probado nos dice exactamente que soporta su camara.
     */
    fun diagnostics(): String {
        fun probe(endpoint: String, method: String): String =
            runCatching { call(endpoint, method).toString() }
                .getOrElse { "ERROR: ${it.message}" }

        refreshCapabilities()
        val api = apiList.sorted()
        return buildString {
            appendLine("SonyLiveMonitor diagnostics")
            appendLine("Model: ${modelName ?: "unknown (SSDP not used)"}")
            appendLine("Camera endpoint: $cameraEndpoint")
            appendLine("Camera host: ${cameraHost ?: "unknown (SSDP not used)"}")
            appendLine("getVersions: ${probe(cameraEndpoint, "getVersions")}")
            appendLine("getApplicationInfo: ${probe(cameraEndpoint, "getApplicationInfo")}")
            appendLine("avContent getSchemeList: ${probe(avContentEndpoint, "getSchemeList")}")
            appendLine("getAvailableApiList (${api.size}):")
            api.forEach { appendLine("- $it") }
        }
    }

    /** Prepara la camara y devuelve la URL del stream de liveview. */
    fun startLiveview(endpoint: String): String {
        // La a6000 exige startRecMode antes del liveview; en otros modelos
        // puede no existir o estar ya activo — ambos casos son ignorables.
        try {
            call(endpoint, "startRecMode")
        } catch (_: CameraException) {
        }
        // La lista de metodos disponibles crece tras startRecMode: refrescar
        // aqui para que el gating de la UI vea la lista completa.
        refreshCapabilities()
        val raw = call(endpoint, "startLiveview").getString(0)
        // Algunos modelos devuelven el stream con la IP P2P fija incluso en
        // modo infraestructura: usar la IP aprendida por SSDP sin cambiar
        // puerto/path/query. Si la URL ya es correcta, queda intacta.
        return CameraHostRewriter.rewriteHost(
            raw, cameraHost ?: CameraHostRewriter.hostOf(endpoint)
        )
    }
}
