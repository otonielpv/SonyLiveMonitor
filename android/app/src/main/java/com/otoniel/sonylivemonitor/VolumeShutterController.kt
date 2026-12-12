package com.otoniel.sonylivemonitor

/**
 * Configuracion del disparador por teclas de volumen.
 *
 * El valor por defecto es false: la funcion solo se activa cuando el usuario la
 * enciende desde la pestana App del panel de la pantalla principal.
 */
object VolumeShutterSettings {
    const val PREF_KEY = "volume_shutter"
    const val DEFAULT_ENABLED = false

    /** Resuelve el valor guardado; null representa "clave no configurada". */
    fun enabledOrDefault(saved: Boolean?): Boolean = saved ?: DEFAULT_ENABLED
}

/**
 * Logica pura (sin dependencias de Android) para mapear y desduplicar pulsaciones.
 * Los keycodes coinciden con KeyEvent.KEYCODE_VOLUME_UP/DOWN de Android; se
 * declaran aqui para que las pruebas JVM no dependan de android.jar.
 */
object VolumeShutterKeys {
    const val KEYCODE_VOLUME_UP = 24
    const val KEYCODE_VOLUME_DOWN = 25

    fun isVolumeKey(keyCode: Int): Boolean =
        keyCode == KEYCODE_VOLUME_UP || keyCode == KEYCODE_VOLUME_DOWN

    fun shouldIntercept(
        enabled: Boolean,
        liveViewActive: Boolean,
        textInputActive: Boolean,
        modalDialogActive: Boolean,
    ): Boolean = enabled && liveViewActive && !textInputActive && !modalDialogActive

    /**
     * Estado de pulsaciones por keycode. Devuelve true solo para la primera
     * pulsacion no repetida de una tecla que no estaba ya marcada como pulsada.
     * Los eventos repetidos de Android (repeatCount > 0) no disparan.
     */
    class PressState {
        private val pressed = mutableSetOf<Int>()

        fun onKeyDown(keyCode: Int, repeatCount: Int): Boolean {
            if (!isVolumeKey(keyCode) || repeatCount > 0) return false
            return pressed.add(keyCode)
        }

        fun onKeyUp(keyCode: Int) {
            pressed.remove(keyCode)
        }

        fun clear() {
            pressed.clear()
        }
    }
}
