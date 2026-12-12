package com.otoniel.sonylivemonitor

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class VolumeShutterControllerTest {
    @Test
    fun `volume shutter is disabled by default`() {
        assertFalse(VolumeShutterSettings.DEFAULT_ENABLED)
        assertFalse(VolumeShutterSettings.enabledOrDefault(null))
    }

    @Test
    fun `saved preference value overrides default`() {
        assertTrue(VolumeShutterSettings.enabledOrDefault(true))
        assertFalse(VolumeShutterSettings.enabledOrDefault(false))
    }

    @Test
    fun `both volume keys are mapped and other keys are not`() {
        assertTrue(VolumeShutterKeys.isVolumeKey(VolumeShutterKeys.KEYCODE_VOLUME_UP))
        assertTrue(VolumeShutterKeys.isVolumeKey(VolumeShutterKeys.KEYCODE_VOLUME_DOWN))
        assertFalse(VolumeShutterKeys.isVolumeKey(4)) // KEYCODE_BACK
        assertFalse(VolumeShutterKeys.isVolumeKey(66)) // KEYCODE_ENTER
    }

    @Test
    fun `intercept requires enabled live view and no text input or dialog`() {
        assertTrue(
            VolumeShutterKeys.shouldIntercept(
                enabled = true,
                liveViewActive = true,
                textInputActive = false,
                modalDialogActive = false,
            )
        )
        assertFalse(
            VolumeShutterKeys.shouldIntercept(
                enabled = false,
                liveViewActive = true,
                textInputActive = false,
                modalDialogActive = false,
            )
        )
        assertFalse(
            VolumeShutterKeys.shouldIntercept(
                enabled = true,
                liveViewActive = false,
                textInputActive = false,
                modalDialogActive = false,
            )
        )
        assertFalse(
            VolumeShutterKeys.shouldIntercept(
                enabled = true,
                liveViewActive = true,
                textInputActive = true,
                modalDialogActive = false,
            )
        )
        assertFalse(
            VolumeShutterKeys.shouldIntercept(
                enabled = true,
                liveViewActive = true,
                textInputActive = false,
                modalDialogActive = true,
            )
        )
    }

    @Test
    fun `repeat and held down events do not trigger twice`() {
        val state = VolumeShutterKeys.PressState()
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 0))
        assertFalse(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 1))
        assertFalse(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 0))

        state.onKeyUp(VolumeShutterKeys.KEYCODE_VOLUME_UP)
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 0))
    }

    @Test
    fun `volume down triggers independently and clear resets held state`() {
        val state = VolumeShutterKeys.PressState()
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 0))
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_DOWN, 0))

        state.clear()
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_UP, 0))
        assertTrue(state.onKeyDown(VolumeShutterKeys.KEYCODE_VOLUME_DOWN, 0))
    }
}
