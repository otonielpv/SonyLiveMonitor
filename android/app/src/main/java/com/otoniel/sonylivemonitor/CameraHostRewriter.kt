package com.otoniel.sonylivemonitor

import java.net.URI

/**
 * Reescritura generica del host de endpoints Sony devueltos por SSDP/description.
 *
 * Algunas camaras publican en su XML un ActionList_URL fijo a 192.168.122.1
 * (IP del modo P2P) incluso cuando estan conectadas a un router de terceros
 * y han recibido otra IP por DHCP. Solo reemplazamos ese host legacy;
 * cualquier otra URL (o un host ya correcto) se devuelve intacta.
 */
object CameraHostRewriter {

    const val LEGACY_HOST = "192.168.122.1"

    /** Extrae el host de una URL sin lanzar excepcion (null si no es valida). */
    fun hostOf(url: String?): String? {
        if (url.isNullOrBlank()) return null
        return runCatching { URI(url).host }
            .getOrNull()
            ?.let { plainHost(it) }
            ?.takeIf { it.isNotEmpty() }
    }

    /**
     * Host que debe sustituir al legacy. El source IP del UDP de SSDP manda;
     * si no esta disponible se usa el host del endpoint ya conocido.
     * Un source IP legacy se devuelve tal cual: eso desactiva la reescritura
     * y preserva el funcionamiento P2P original.
     */
    fun preferredHost(sourceIp: String?, endpoint: String?): String? {
        val source = sourceIp?.trim()?.takeIf { it.isNotEmpty() }
        if (source != null) return plainHost(source)
        return hostOf(endpoint)
    }

    /**
     * Sustituye el host unicamente si [url] apunta a [LEGACY_HOST] y
     * [actualHost] es un host distinto y utilizable. Conserva esquema, puerto,
     * ruta, query y fragmento.
     */
    fun rewriteHost(url: String, actualHost: String?): String {
        val replacement = actualHost?.trim()?.takeIf { it.isNotEmpty() } ?: return url
        val plain = plainHost(replacement)
        if (plain.equals(LEGACY_HOST, ignoreCase = true)) return url

        val uri = runCatching { URI(url) }.getOrNull() ?: return url
        val current = uri.host?.let { plainHost(it) } ?: return url
        if (!current.equals(LEGACY_HOST, ignoreCase = true)) return url

        val portPart = if (uri.port >= 0) ":${uri.port}" else ""
        val userInfoPart = uri.userInfo?.let { "$it@" } ?: ""
        return buildString {
            append(uri.scheme).append("://").append(userInfoPart)
                .append(normalizeHost(plain)).append(portPart)
            uri.rawPath?.let { append(it) }
            uri.rawQuery?.let { append('?').append(it) }
            uri.rawFragment?.let { append('#').append(it) }
        }
    }

    /** IPv6 literal debe ir entre corchetes dentro de una URL. */
    private fun normalizeHost(host: String): String {
        val stripped = plainHost(host)
        return if (stripped.contains(':')) "[$stripped]" else stripped
    }

    /** Host sin zona (scope id) ni corchetes: comparable y reutilizable. */
    fun plainHost(host: String): String =
        host.substringBefore('%').trim().removePrefix("[").removeSuffix("]")
}
