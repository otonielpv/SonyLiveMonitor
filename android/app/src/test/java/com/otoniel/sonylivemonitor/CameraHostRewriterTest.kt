package com.otoniel.sonylivemonitor

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class CameraHostRewriterTest {

    @Test
    fun rewritesLegacyEndpointPreservingPortAndPath() {
        assertEquals(
            "http://192.168.1.50:8080/sony/camera",
            CameraHostRewriter.rewriteHost(
                "http://192.168.122.1:8080/sony/camera", "192.168.1.50",
            ),
        )
    }

    @Test
    fun rewritesLiveviewUrlPreservingQueryAndFragment() {
        assertEquals(
            "http://192.168.1.50:8080/liveview.php?x=1#seg",
            CameraHostRewriter.rewriteHost(
                "http://192.168.122.1:8080/liveview.php?x=1#seg", "192.168.1.50",
            ),
        )
    }

    @Test
    fun leavesAlreadyCorrectUrlUntouched() {
        val url = "http://192.168.1.50:8080/liveview.php?x=1"
        assertEquals(url, CameraHostRewriter.rewriteHost(url, "192.168.1.50"))
    }

    @Test
    fun leavesUnrelatedHostUntouched() {
        val url = "http://example.com:80/stream"
        assertEquals(url, CameraHostRewriter.rewriteHost(url, "192.168.1.50"))
    }

    @Test
    fun ignoresLegacyReplacementHost() {
        val url = "http://192.168.122.1:8080/sony/camera"
        assertEquals(url, CameraHostRewriter.rewriteHost(url, "192.168.122.1"))
        assertEquals(url, CameraHostRewriter.rewriteHost(url, null))
    }

    @Test
    fun bracketsIpv6Replacement() {
        assertEquals(
            "http://[fe80::1]:8080/liveview.php",
            CameraHostRewriter.rewriteHost(
                "http://192.168.122.1:8080/liveview.php", "fe80::1%wlan0",
            ),
        )
    }

    @Test
    fun preferredHostDropsIpv6ScopeAndBrackets() {
        assertEquals(
            "fe80::1",
            CameraHostRewriter.preferredHost("fe80::1%wlan0", null),
        )
    }

    @Test
    fun ssdpSourceIpWinsOverEndpointHost() {
        assertEquals(
            "192.168.1.60",
            CameraHostRewriter.preferredHost(
                "192.168.1.60", "http://192.168.1.50:8080/sony/camera",
            ),
        )
    }

    @Test
    fun endpointHostIsFallbackWhenSourceMissing() {
        assertEquals(
            "192.168.1.50",
            CameraHostRewriter.preferredHost(null, "http://192.168.1.50:8080/sony/camera"),
        )
        assertNull(CameraHostRewriter.preferredHost(null, null))
    }

    @Test
    fun legacySsdpSourceDisablesRewrite() {
        val host = CameraHostRewriter.preferredHost(
            "192.168.122.1", "http://192.168.1.50:8080/sony/camera",
        )
        val url = "http://192.168.122.1:8080/liveview.php"
        assertEquals(url, CameraHostRewriter.rewriteHost(url, host))
    }
}
