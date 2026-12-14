package com.otoniel.sonylivemonitor

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.res.ColorStateList
import android.content.pm.PackageManager
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.net.wifi.WifiConfiguration
import android.net.wifi.WifiManager
import android.net.wifi.WifiNetworkSpecifier
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.text.InputType
import android.text.SpannableString
import android.text.Spanned
import android.text.style.ImageSpan
import android.text.style.ReplacementSpan
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.OrientationEventListener
import android.view.SurfaceView
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.GridLayout
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.PrintWriter
import java.io.StringWriter
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicInteger

class MainActivity : Activity() {

    companion object {
        private const val WIFI_PERMISSION_REQUEST = 1001
        private const val CAMERA_PERMISSION_REQUEST = 1002
    }

    private enum class Grid { OFF, TERCIOS, TERCIOS_DIAG, CRUZ }
    private enum class VideoSource { WIFI, HDMI }

    private enum class PeakingColor(val label: String, val argb: Int) {
        OFF("off", Color.TRANSPARENT),
        RED("red", Color.argb(230, 255, 32, 32)),
        YELLOW("yellow", Color.argb(230, 255, 220, 0)),
        WHITE("white", Color.argb(235, 255, 255, 255)),
    }

    // Umbrales sobre el gradiente Sobel a resolucion completa. Al calcularse por
    // pixel (no sobre pares de 2px como antes) las magnitudes son menores, y con
    // supresion de no-maximos solo sobrevive la cresta del borde, asi que se
    // pueden usar umbrales mas bajos sin ensuciar.
    private enum class PeakingSensitivity(val label: String, val shortLabel: String, val threshold: Int) {
        LOW("low", "L", 190), MEDIUM("medium", "M", 130), HIGH("high", "H", 80),
    }

    /** Ajuste editable en vivo desde la barra inferior. */
    private class Setting(
        val title: String,
        val getMethod: String,
        val setMethod: String,
        val numeric: Boolean = false,  // el setter espera un numero, no un string
        val chipLabel: (String) -> String,
    ) {
        // getAvailableX sirve para construir el selector; getX devuelve el
        // valor actual de forma fiable al iniciar la sesion.
        val currentMethod: String get() = getMethod.replace("getAvailable", "get")
    }

    private val settings = listOf(
        Setting("ISO", "getAvailableIsoSpeedRate", "setIsoSpeedRate") { "ISO $it" },
        Setting("Shutter", "getAvailableShutterSpeed", "setShutterSpeed") { it },
        Setting("Aperture", "getAvailableFNumber", "setFNumber") { "f/$it" },
        Setting("Focus", "getAvailableFocusMode", "setFocusMode") { Strings.tv(it) },
        Setting("Drive", "getAvailableContShootingMode", "setContShootingMode") { "${Strings.t("Drive")} ${Strings.tv(it)}" },
        Setting("Flash", "getAvailableFlashMode", "setFlashMode") { "${Strings.t("Flash")} ${Strings.tv(it)}" },
        // Self-timer current value arrives as a string ("0"/"2"/"10"...). The
        // "T:%ds" template has a %d, so format only when it really is numeric;
        // otherwise show the raw value. Passing a String to %d used to throw
        // IllegalFormatConversionException on the UI thread and crash the app.
        Setting("Timer", "getAvailableSelfTimer", "setSelfTimer", numeric = true) {
            it.toIntOrNull()?.let { secs -> Strings.tf("T:%ds", secs) } ?: it
        },
    )

    private lateinit var surface: SurfaceView
    private lateinit var uvcPreviewSink: SurfaceView
    private lateinit var connectivity: ConnectivityManager
    private val apiExecutor = Executors.newSingleThreadExecutor()
    private val eventExecutor = Executors.newSingleThreadExecutor()
    private val eventListenerRunning = AtomicBoolean(false)
    private val captureEventLock = Any()
    private var lastCameraStatus: String? = null
    private var appCapturePendingAt = 0L

    @Volatile private var active = false
    @Volatile private var openingGallery = false
    private val lifecycleLock = Any()
    private val sessionGeneration = AtomicInteger(0)
    private var currentStream: LiveviewStream? = null
    private var currentUvcSource: UvcVideoSource? = null
    private var worker: Thread? = null
    private var wifiLock: WifiManager.WifiLock? = null
    private var networkCallback: ConnectivityManager.NetworkCallback? = null

    @Volatile private var directNetwork: Network? = null
    /** Conectado a la camara en modo STA (misma red local, sin Wi-Fi Direct). */
    @Volatile private var staConnected = false
    private var directCallback: ConnectivityManager.NetworkCallback? = null
    private var pendingWifiCredentials: Pair<String, String>? = null

    @Volatile private var grid = Grid.OFF
    @Volatile private var meterOn = false
    @Volatile private var peakingColor = PeakingColor.OFF
    @Volatile private var peakingSensitivity = PeakingSensitivity.MEDIUM
    @Volatile private var rotation = 0  // 0/90/180/270 grados de rotacion del render
    @Volatile private var deviceRotation = 0
    private val rotatableIconViews = mutableListOf<View>()
    private val orientationListener by lazy {
        object : OrientationEventListener(this@MainActivity) {
            override fun onOrientationChanged(orientation: Int) {
                if (orientation == ORIENTATION_UNKNOWN) return
                val next = when (orientation) {
                    in 45 until 135 -> 90
                    in 135 until 225 -> 180
                    in 225 until 315 -> 270
                    else -> 0
                }
                if (next != deviceRotation) {
                    deviceRotation = next
                    runOnUiThread { applyDeviceRotation() }
                }
            }
        }
    }
    @Volatile private var mirror = false  // espejo horizontal del render (modo selfie)
    @Volatile private var capturing = false
    @Volatile private var lastFitRect = RectF()
    // Same fit as lastFitRect but ignoring the open sheet, used for HUD anchoring.
    private val hudFitRect = RectF()
    @Volatile private var focusMarker: Pair<Float, Float>? = null
    @Volatile private var focusMarkerUntil = 0L
    @Volatile private var touchFocusActive = false
    @Volatile private var videoSource = VideoSource.WIFI
    private val frameMatrix = Matrix()
    private val frameSrcCorners = FloatArray(8)
    private val frameDstCorners = FloatArray(8)

    // Margenes seguros frente al agujero de camara (cutout) y barras del sistema
    @Volatile private var safeInsetLeft = 0
    @Volatile private var safeInsetTop = 0
    @Volatile private var safeInsetRight = 0
    @Volatile private var safeInsetBottom = 0

    // Hueco que el panel de control resta al area de video
    @Volatile private var videoTopInset = 0
    // Top used only for HUD/alerts: the open panel must not push them down.
    @Volatile private var hudTopInset = 0
    @Volatile private var videoBottomInset = 0
    @Volatile private var videoRightInset = 0
    @Volatile private var previewIs169 = false

    private lateinit var panel: LinearLayout
    private lateinit var panelContainer: ScrollView
    private lateinit var panelFrame: FrameLayout
    private lateinit var cameraDock: LinearLayout
    private var dockHeight = 0
    private var panelVisible = false
    private lateinit var topBar: FrameLayout
    private lateinit var zoomBar: LinearLayout
    private lateinit var dockPhoto: Button
    private lateinit var dockVideo: Button
    private lateinit var controlGrid: GridLayout
    // Chips agrupados por pestana del panel: Camera / View / App
    private val cameraChips = mutableListOf<Button>()
    private val viewChips = mutableListOf<Button>()
    private val appChips = mutableListOf<Button>()
    private val tabGroups get() = listOf(cameraChips, viewChips, appChips)
    private val tabButtons = mutableListOf<Button>()
    private var panelTab = 0

    // Feedback de zoom (la API da porcentaje; los mm son estimados 16-50)
    @Volatile private var zoomText: String? = null
    @Volatile private var zoomTextUntil = 0L

    private lateinit var btnConnect: Button
    private lateinit var btnVideoSource: Button
    private lateinit var btnGallery: Button
    private lateinit var btnGeotag: Button
    private lateinit var btnVolShutter: Button
    private val zoomChips = mutableListOf<Button>()
    private lateinit var btnGrid: Button
    private lateinit var btnMeter: Button
    private lateinit var btnPeaking: Button
    private lateinit var btnPeakingSensitivity: Button
    private lateinit var btnHud: Button
    private lateinit var btnHudItems: Button
    private lateinit var btnRot: Button
    private lateinit var btnShutter: CameraShutterButton
    private val chips = mutableMapOf<Setting, Button>()
    private val topSettingTitles = setOf("ISO", "Shutter", "Aperture", "Flash")
    private val topSettingButtons = mutableMapOf<Setting, View>()
    private lateinit var chipEv: Button
    private lateinit var chipWb: Button

    @Volatile private var hudOn = true
    // HUD able to pick which items show and how the exposure line is rendered.
    @Volatile private var hudShowDiag = true
    @Volatile private var hudShowIso = true
    @Volatile private var hudShowShutter = true
    @Volatile private var hudShowEv = true
    @Volatile private var hudShowF = true
    @Volatile private var hudExpoBig = true
    @Volatile private var volumeShutterEnabled = VolumeShutterSettings.DEFAULT_ENABLED
    private val volumeShutterPresses = VolumeShutterKeys.PressState()
    private var modalDialog: AlertDialog? = null
    @Volatile private var shootMode = "still"
    @Volatile private var movieRecording = false
    @Volatile private var evStepIndex = 1

    // Valores de exposicion actuales para la linea HUD sobre el zoom W/T.
    // Se escriben desde el hilo UI y se leen desde el hilo de render.
    @Volatile private var hudIso: String? = null
    @Volatile private var hudShutter: String? = null
    @Volatile private var hudF: String? = null
    @Volatile private var hudEv: String? = null

    // Salud del WiFi de la camara: ayuda a saber si unos fps bajos vienen de la
    // senal (RSSI/velocidad de enlace) o de la propia camara. Se muestrea en el
    // bucle del monitor y se pinta como segunda linea del HUD.
    @Volatile private var wifiRssi = 0          // dBm; 0 = desconocido
    @Volatile private var wifiLinkMbps = 0      // Mbps; 0 = desconocido
    // Canal de la camara (la a6000 sortea 1/6/11 en cada arranque) y redes
    // vecinas que lo pisan: permite saber si conviene reabrir la app en la
    // camara para que elija otro canal. -1 = desconocido.
    @Volatile private var wifiChannel = -1
    @Volatile private var wifiOverlapping = -1
    private var lastWifiSampleAt = 0L
    private lateinit var valueStrip: HorizontalScrollView
    private lateinit var valueRow: LinearLayout
    private var openSetting: Any? = null  // Setting o "EV"

    // -- pintura ---------------------------------------------------------------

    private val hudPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.rgb(0, 255, 128); textSize = 34f
        setShadowLayer(3f, 0f, 2f, 0xCC000000.toInt())
    }
    // Segunda linea del HUD (WiFi): mismo tamano, color segun la calidad de senal
    private val wifiPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        textSize = 30f
        setShadowLayer(3f, 0f, 2f, 0xCC000000.toInt())
    }
    // Linea de exposicion (ISO/obturador/EV/F) sobre el zoom W/T: blanca, negrita,
    // semitransparente.
    private val expoPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(190, 255, 255, 255)
        textSize = 30f
        typeface = Typeface.DEFAULT_BOLD
        setShadowLayer(3f, 0f, 2f, 0x99000000)
    }
    // Big exposure readouts (selfie / front-camera use): white bold text with a
    // thin dark outline so it stays readable over any scene without covering
    // the composition with solid boxes.
    private val expoBigPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        textSize = 44f
        typeface = Typeface.DEFAULT_BOLD
        textAlign = Paint.Align.CENTER
    }
    private val expoStrokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.BLACK
        typeface = Typeface.DEFAULT_BOLD
        textAlign = Paint.Align.CENTER
        style = Paint.Style.STROKE
    }
    private val alertPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.rgb(255, 64, 64); textSize = 44f
    }
    private val bitmapPaint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(140, 255, 255, 255); strokeWidth = 2f; style = Paint.Style.STROKE
    }
    private val focusPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.rgb(255, 200, 0); strokeWidth = 4f; style = Paint.Style.STROKE
    }
    private val peakingPaint = Paint().apply { isFilterBitmap = false }

    /** Sobel a resolucion completa con supresion de no-maximos, de modo que solo
     *  se marca la cresta del borde (linea de ~1px) y no su relleno. Esto imita
     *  el peaking fino de la Sony y evita colorear bordes anchos y desenfocados.
     *  Mantiene sus buffers para no generar basura en cada frame y alterna dos
     *  mascaras para el compositor. */
    private class FocusPeakingProcessor {
        private var sourcePixels = IntArray(0)
        private var luma = ByteArray(0)
        // El maximo |gx|+|gy| de Sobel es 2040: Short evita 2 bytes/pixel.
        private var grad = ShortArray(0)
        private var maskPixels = IntArray(0)
        private var maskWidth = 0
        private var maskHeight = 0
        private var masks = arrayOfNulls<Bitmap>(2)
        private var maskIndex = 0

        fun compute(source: Bitmap, color: PeakingColor, sensitivity: PeakingSensitivity): Bitmap? {
            if (color == PeakingColor.OFF || source.width < 6 || source.height < 6) return null
            val w = source.width
            val h = source.height
            if (sourcePixels.size != w * h) sourcePixels = IntArray(w * h)
            if (w != maskWidth || h != maskHeight) {
                maskWidth = w; maskHeight = h
                luma = ByteArray(w * h)
                grad = ShortArray(w * h)
                maskPixels = IntArray(w * h)
                masks = arrayOfNulls(2)
                maskIndex = 0
            }
            source.getPixels(sourcePixels, 0, w, 0, 0, w, h)
            var p = 0
            val n = w * h
            while (p < n) {
                val c = sourcePixels[p]
                luma[p] = (((c shr 16 and 0xFF) * 54 + (c shr 8 and 0xFF) * 183 +
                    (c and 0xFF) * 19) shr 8).toByte()
                p++
            }

            // Paso 1: magnitud del gradiente Sobel en cada pixel interior.
            val threshold = sensitivity.threshold
            var y = 1
            while (y < h - 1) {
                var x = 1
                while (x < w - 1) {
                    val i = y * w + x
                    val tl = luma[i - w - 1].toInt() and 0xFF
                    val tc = luma[i - w].toInt() and 0xFF
                    val tr = luma[i - w + 1].toInt() and 0xFF
                    val ml = luma[i - 1].toInt() and 0xFF
                    val mr = luma[i + 1].toInt() and 0xFF
                    val bl = luma[i + w - 1].toInt() and 0xFF
                    val bc = luma[i + w].toInt() and 0xFF
                    val br = luma[i + w + 1].toInt() and 0xFF
                    val gx = -tl + tr - 2 * ml + 2 * mr - bl + br
                    val gy = -tl - 2 * tc - tr + bl + 2 * bc + br
                    grad[i] = (kotlin.math.abs(gx) + kotlin.math.abs(gy)).toShort()
                    x++
                }
                y++
            }

            // Paso 2: solo marcamos donde el gradiente supera el umbral y es un
            // maximo local frente a los dos vecinos perpendiculares al borde.
            // Asi la banda ancha de un borde borroso se reduce a su cresta y
            // desaparece cuando la transicion es suave (desenfocada).
            maskPixels.fill(Color.TRANSPARENT)
            val argb = color.argb
            y = 1
            while (y < h - 1) {
                var x = 1
                while (x < w - 1) {
                    val i = y * w + x
                    val g = grad[i].toInt() and 0xFFFF
                    if (g >= threshold &&
                        g >= (grad[i - 1].toInt() and 0xFFFF) &&
                        g >= (grad[i + 1].toInt() and 0xFFFF) &&
                        g >= (grad[i - w].toInt() and 0xFFFF) &&
                        g >= (grad[i + w].toInt() and 0xFFFF)
                    ) {
                        maskPixels[i] = argb
                    }
                    x++
                }
                y++
            }
            val bitmap = masks[maskIndex] ?: Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
                .also { masks[maskIndex] = it }
            bitmap.setPixels(maskPixels, 0, w, 0, 0, w, h)
            maskIndex = (maskIndex + 1) % masks.size
            return bitmap
        }
    }

    // -- ciclo de vida -----------------------------------------------------------

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        installCrashHandler()
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        connectivity = getSystemService(ConnectivityManager::class.java)

        grid = Grid.entries[getPreferences(MODE_PRIVATE).getInt("grid", 0)]
        meterOn = getPreferences(MODE_PRIVATE).getBoolean("meter", false)
        peakingColor = PeakingColor.entries.getOrElse(
            getPreferences(MODE_PRIVATE).getInt("peaking_color", 0)
        ) { PeakingColor.OFF }
        peakingSensitivity = PeakingSensitivity.entries.getOrElse(
            getPreferences(MODE_PRIVATE).getInt("peaking_sensitivity", 1)
        ) { PeakingSensitivity.MEDIUM }
        rotation = getPreferences(MODE_PRIVATE).getInt("rot", 0)
        mirror = getPreferences(MODE_PRIVATE).getBoolean("mirror", false)
        hudOn = getPreferences(MODE_PRIVATE).getBoolean("hud", true)
        hudShowDiag = getPreferences(MODE_PRIVATE).getBoolean("hud_diag", true)
        hudShowIso = getPreferences(MODE_PRIVATE).getBoolean("hud_iso", true)
        hudShowShutter = getPreferences(MODE_PRIVATE).getBoolean("hud_shutter", true)
        hudShowEv = getPreferences(MODE_PRIVATE).getBoolean("hud_ev", true)
        hudShowF = getPreferences(MODE_PRIVATE).getBoolean("hud_f", true)
        hudExpoBig = getPreferences(MODE_PRIVATE).getBoolean("hud_expo_big", true)
        panelTab = getPreferences(MODE_PRIVATE).getInt("panel_tab", 0).coerceIn(0, 2)
        videoSource = VideoSource.entries.getOrElse(
            getPreferences(MODE_PRIVATE).getInt("video_source", VideoSource.WIFI.ordinal)
        ) { VideoSource.WIFI }
        // Volume-key shutter defaults to on; the App tab chip turns it off for
        // people who want the volume keys to behave normally.
        volumeShutterEnabled = getPreferences(MODE_PRIVATE).getBoolean("vol_shutter", true)

        val root = FrameLayout(this)
        // Superficie diminuta y oculta tras el monitor. SurfaceFlinger consume
        // aqui la salida UVC mientras el callback entrega los frames al renderer.
        uvcPreviewSink = SurfaceView(this)
        root.addView(uvcPreviewSink, FrameLayout.LayoutParams(2, 2))
        surface = SurfaceView(this)
        surface.setOnTouchListener { v, ev -> onSurfaceTouch(v, ev) }
        root.addView(surface)
        root.addView(
            buildBottomBar(),
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT,
                Gravity.TOP,
            ),
        )
        root.addView(
            buildCameraDock(),
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM,
            ),
        )
        root.addView(
            buildTopBar(),
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.TOP,
            ),
        )
        root.addView(
            valueStrip,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.TOP,
            ).apply {
                topMargin = (58 * resources.displayMetrics.density).toInt()
            },
        )
        root.addView(
            buildZoomBar(),
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL,
            ).apply {
                bottomMargin = (160 * resources.displayMetrics.density).toInt()
            },
        )
        // The top controls must stay above the sheet when it is expanded.
        root.bringChildToFront(topBar)
        applyWindowInsets(root)
        setContentView(root)
        hideSystemBars()
        applyDeviceRotation()
        reportLastCrashIfAny()
    }

    // -- crash capture -----------------------------------------------------------
    // The app has no Application class; installing here is early enough for any
    // crash after launch. We persist the stack (survives the process death) and
    // mirror it to logcat so a single repro gives us the exact trace, then
    // surface it on the next launch with a Share button.

    private fun crashFile(): File {
        val dir = runCatching { getExternalFilesDir(null) }.getOrNull() ?: filesDir
        return File(dir, "last_crash.txt")
    }

    private fun installCrashHandler() {
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            runCatching {
                android.util.Log.e("SLM-CRASH", "Uncaught on ${thread.name}", error)
                val sw = StringWriter()
                PrintWriter(sw).use { error.printStackTrace(it) }
                val body = buildString {
                    appendLine("time = ${java.util.Date()}")
                    appendLine("thread = ${thread.name}")
                    appendLine("device = ${Build.MANUFACTURER} ${Build.MODEL} / API ${Build.VERSION.SDK_INT}")
                    appendLine()
                    append(sw.toString())
                }
                crashFile().writeText(body)
            }
            if (previous != null) {
                previous.uncaughtException(thread, error)
            } else {
                android.os.Process.killProcess(android.os.Process.myPid())
                kotlin.system.exitProcess(10)
            }
        }
    }

    private fun reportLastCrashIfAny() {
        runCatching {
            val f = crashFile()
            if (!f.exists()) return
            val text = f.readText()
            if (text.isBlank()) return
            showTrackedDialog(
                AlertDialog.Builder(this)
                    .setTitle(Strings.t("Last run crashed"))
                    .setMessage(text.take(4000))
                    .setPositiveButton(Strings.t("Share")) { _, _ ->
                        startActivity(Intent.createChooser(
                            Intent(Intent.ACTION_SEND).setType("text/plain")
                                .putExtra(Intent.EXTRA_TEXT, text),
                            Strings.t("Share crash"),
                        ))
                        runCatching { f.delete() }
                    }
                    .setNegativeButton(Strings.t("Close")) { _, _ -> runCatching { f.delete() } }
            )
        }
    }

    override fun onStart() {
        super.onStart()
        orientationListener.enable()
        GeotagManager.start(applicationContext)
        updateGeotagChip()
        if (videoSource == VideoSource.HDMI &&
            checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.CAMERA), CAMERA_PERMISSION_REQUEST)
        }
        openingGallery = false
        volumeShutterPresses.clear()
        val thread = synchronized(lifecycleLock) {
            if (active) return
            active = true
            val generation = sessionGeneration.incrementAndGet()
            Thread({ monitorLoop(generation) }, "monitor").also { worker = it }
        }
        acquireWifiLock()
        thread.start()
    }

    override fun onStop() {
        super.onStop()
        orientationListener.disable()
        GeotagManager.stop()
        volumeShutterPresses.clear()
        val (stream, uvc, thread) = synchronized(lifecycleLock) {
            active = false
            sessionGeneration.incrementAndGet()
            val result = Triple(currentStream, currentUvcSource, worker)
            currentStream = null
            currentUvcSource = null
            worker = null
            result
        }
        // close() despierta inmediatamente cualquier lectura/espera de red.
        stream?.stop()
        uvc?.stop()
        thread?.interrupt()
        SonyCamera.cancelEventWait()
        wifiLock?.let { if (it.isHeld) it.release() }
        wifiLock = null
        networkCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        networkCallback = null
        // Nota: NO liberamos directCallback aqui — soltarlo desconectaria la
        // WiFi de la camara cada vez que la app pasa a segundo plano.
        // GalleryActivity comparte esta conexion: no soltar el NetworkRequest
        // al abrirla, pues las redes DIRECT sin Internet no son la ruta por defecto.
        if (!openingGallery) connectivity.bindProcessToNetwork(null)
    }

    private fun isSessionActive(generation: Int): Boolean =
        active && sessionGeneration.get() == generation

    private fun registerStream(stream: LiveviewStream, generation: Int): Boolean =
        synchronized(lifecycleLock) {
            if (!isSessionActive(generation)) false
            else {
                currentStream = stream
                true
            }
        }

    private fun registerUvcSource(source: UvcVideoSource, generation: Int): Boolean =
        synchronized(lifecycleLock) {
            if (!isSessionActive(generation)) false
            else {
                currentUvcSource = source
                true
            }
        }

    private fun clearUvcSource(source: UvcVideoSource) {
        synchronized(lifecycleLock) {
            if (currentUvcSource === source) currentUvcSource = null
        }
    }

    /** Reinicia solamente el transporte de video al alternar WiFi/HDMI. */
    private fun restartMonitor() {
        var oldStream: LiveviewStream? = null
        var oldUvc: UvcVideoSource? = null
        var oldWorker: Thread? = null
        lateinit var replacement: Thread
        synchronized(lifecycleLock) {
            if (!active) return
            val generation = sessionGeneration.incrementAndGet()
            oldStream = currentStream
            oldUvc = currentUvcSource
            oldWorker = worker
            currentStream = null
            currentUvcSource = null
            replacement = Thread({ monitorLoop(generation) }, "monitor")
            worker = replacement
        }
        oldStream?.stop()
        oldUvc?.stop()
        oldWorker?.interrupt()
        replacement.start()
    }

    private fun clearStream(stream: LiveviewStream) {
        synchronized(lifecycleLock) {
            if (currentStream === stream) currentStream = null
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        directCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        directCallback = null
        SonyCamera.cancelEventWait()
        apiExecutor.shutdownNow()
        eventExecutor.shutdownNow()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) hideSystemBars()
    }

    /**
     * Disparador por volumen: solo consume las teclas cuando el monitor esta
     * activo, el interruptor esta encendido y no hay un dialogo o campo de
     * texto que deba recibirlas. El resto de teclas (incluido Back) siguen su
     * comportamiento normal del sistema.
     */
    override fun dispatchKeyEvent(event: KeyEvent): Boolean {
        val intercept = VolumeShutterKeys.shouldIntercept(
            enabled = volumeShutterEnabled,
            liveViewActive = active && !openingGallery && !isFinishing,
            textInputActive = currentFocus is EditText,
            modalDialogActive = modalDialog?.isShowing == true,
        ) && VolumeShutterKeys.isVolumeKey(event.keyCode)
        if (!intercept) return super.dispatchKeyEvent(event)

        when (event.action) {
            KeyEvent.ACTION_DOWN -> {
                if (!volumeShutterPresses.onKeyDown(event.keyCode, event.repeatCount)) return true
                takePicture()
                return true
            }
            KeyEvent.ACTION_UP -> {
                volumeShutterPresses.onKeyUp(event.keyCode)
                return true
            }
            else -> return super.dispatchKeyEvent(event)
        }
    }

    /** Registra dialogos abiertos para no robarles las teclas de volumen. */
    private fun showTrackedDialog(builder: AlertDialog.Builder): AlertDialog {
        val dialog = builder.show()
        modalDialog = dialog
        dialog.setOnDismissListener { if (modalDialog === dialog) modalDialog = null }
        return dialog
    }

    /**
     * Mantiene el chip WiFi despierto mientras la app esta en primer plano.
     * Sin esto, el ahorro de energia WiFi (agresivo en Samsung, sobre todo
     * en redes sin internet como la de la camara) mete latencia a rafagas
     * en el liveview. LOW_LATENCY solo actua con pantalla encendida y app
     * en primer plano: exactamente el caso de uso de un monitor.
     */
    @Suppress("DEPRECATION")
    private fun acquireWifiLock() {
        if (wifiLock?.isHeld == true) return
        val wifi = applicationContext.getSystemService(WifiManager::class.java)
        val mode = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            WifiManager.WIFI_MODE_FULL_LOW_LATENCY
        } else {
            WifiManager.WIFI_MODE_FULL_HIGH_PERF
        }
        wifiLock = wifi.createWifiLock(mode, "sonylivemonitor:liveview").also {
            it.setReferenceCounted(false)
            it.acquire()
        }
    }

    @Suppress("DEPRECATION")
    private fun hideSystemBars() {
        window.decorView.systemUiVisibility =
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
            View.SYSTEM_UI_FLAG_FULLSCREEN or
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE
    }

    /**
     * Lee los margenes del agujero de camara (display cutout) para evitar que el
     * panel, el disparador o el HUD queden ocultos tras el (edge-to-edge en
     * Android 15+). Las barras del sistema no se reservan: esta pantalla las
     * oculta en modo inmersivo y reservarlas dejaria franjas negras fijas.
     */
    private fun applyWindowInsets(root: View) {
        root.setOnApplyWindowInsetsListener { _, insets ->
            val left: Int
            val top: Int
            val right: Int
            val bottom: Int
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                val cutout = insets.getInsets(android.view.WindowInsets.Type.displayCutout())
                left = cutout.left
                top = cutout.top
                right = cutout.right
                bottom = cutout.bottom
            } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                val cutout = insets.displayCutout
                left = cutout?.safeInsetLeft ?: 0
                top = cutout?.safeInsetTop ?: 0
                right = cutout?.safeInsetRight ?: 0
                bottom = cutout?.safeInsetBottom ?: 0
            } else {
                left = 0; top = 0; right = 0; bottom = 0
            }
            safeInsetLeft = left
            safeInsetTop = top
            safeInsetRight = right
            safeInsetBottom = bottom
            if (::panelFrame.isInitialized) {
                panelFrame.setPadding(left, 0, right, 0)
            }
            if (::cameraDock.isInitialized) {
                val density = resources.displayMetrics.density
                cameraDock.setPadding(
                    (12 * density).toInt() + left,
                    (8 * density).toInt(),
                    (12 * density).toInt() + right,
                    (8 * density).toInt() + bottom,
                )
            }
            if (::topBar.isInitialized) {
                topBar.setPadding(left, top, right, 0)
            }
            updatePanelTopMargin()
            updateValueStripTopMargin()
            updateVideoInsets()
            positionZoomBar()
            insets
        }
    }

    /** The settings entry stays visible at the top-right, independent of the dock. */
    private fun buildTopBar(): View {
        val density = resources.displayMetrics.density
        fun dp(value: Int) = (value * density).toInt()
        val bar = FrameLayout(this)
        // Keep the top controls above the settings sheet in every orientation.
        bar.translationZ = 2 * density
        // SurfaceView punches its window region from layout positions, so a
        // sibling drawn with post-layout transforms (the rotated icons) is not
        // composited over it (SurfaceView javadoc). The bar's own opaque
        // background (drawn at layout position, no transform) keeps this strip
        // in the window layer; the icons rotate inside this same opaque area.
        bar.setBackgroundColor(Color.BLACK)
        topBar = bar

        val entries = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        settings.filter { it.title in topSettingTitles }.forEach { setting ->
            val view = when (setting.title) {
                "ISO" -> topTextIcon("ISO", setting.title) { onTopSettingClick(setting) }
                "Aperture" -> topIconView(R.drawable.ic_camera_aperture, setting.title, 9) {
                    onTopSettingClick(setting)
                }
                "Shutter" -> topIconView(R.drawable.ic_camera_shutter, setting.title, 5) {
                    onTopSettingClick(setting)
                }
                else -> topIconButton(settingIcon(setting.title), setting.title) {
                    onTopSettingClick(setting)
                }
            }
            topSettingButtons[setting] = view
            entries.addView(view, LinearLayout.LayoutParams(dp(34), dp(34)).apply {
                setMargins(dp(6), 0, dp(6), 0)
            })
        }
        val settingsButton = topIconButton(FontAwesomeIcons.GEAR, Strings.t("Show or hide controls")) {
            togglePanelVisibility()
        }
        entries.addView(settingsButton, LinearLayout.LayoutParams(dp(34), dp(34)).apply {
            setMargins(dp(6), 0, dp(6), 0)
        })
        bar.addView(entries, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.WRAP_CONTENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.CENTER,
        ).apply {
            topMargin = dp(4)
            bottomMargin = dp(4)
        })
        bar.addOnLayoutChangeListener { _, _, _, _, _, _, _, _, _ ->
            updatePanelTopMargin()
            updateValueStripTopMargin()
        }
        return bar
    }

    private fun onTopSettingClick(setting: Setting) {
        if (SonyCamera.modelName == null) {
            toast(Strings.tf("%s: camera not connected. Tap Link first.", Strings.t(setting.title)))
            return
        }
        toggleValueStrip(setting)
    }

    private fun topIconButton(glyph: String, description: String, onClick: () -> Unit) = Button(this).apply {
        text = glyph
        typeface = FontAwesomeIcons.typeface(this@MainActivity)
        textSize = 16f
        includeFontPadding = false
        gravity = Gravity.CENTER
        contentDescription = description
        isAllCaps = false
        minWidth = 0; minimumWidth = 0
        minHeight = 0; minimumHeight = 0
        setPadding(0, 0, 0, 0)
        elevation = 0f
        stateListAnimator = null
        setTextColor(Color.rgb(236, 238, 242))
        background = RippleDrawable(
            ColorStateList.valueOf(Color.argb(55, 255, 255, 255)),
            GradientDrawable().apply { setColor(Color.TRANSPARENT) },
            null,
        )
        setOnClickListener { onClick() }
        rotatableIconViews += this
    }

    private fun topTextIcon(label: String, description: String, onClick: () -> Unit) = Button(this).apply {
        text = label
        textSize = 14f
        typeface = Typeface.DEFAULT_BOLD
        includeFontPadding = false
        gravity = Gravity.CENTER
        contentDescription = description
        isAllCaps = false
        minWidth = 0; minimumWidth = 0
        minHeight = 0; minimumHeight = 0
        setPadding(0, 0, 0, 0)
        elevation = 0f
        stateListAnimator = null
        setTextColor(Color.rgb(236, 238, 242))
        background = RippleDrawable(
            ColorStateList.valueOf(Color.argb(55, 255, 255, 255)),
            GradientDrawable().apply { setColor(Color.TRANSPARENT) },
            null,
        )
        setOnClickListener { onClick() }
        rotatableIconViews += this
    }

    private fun topIconView(
        drawableRes: Int,
        description: String,
        paddingDp: Int,
        onClick: () -> Unit,
    ): View {
        val density = resources.displayMetrics.density
        val view = ImageView(this).apply {
            setImageResource(drawableRes)
            imageTintList = ColorStateList.valueOf(Color.rgb(236, 238, 242))
            scaleType = ImageView.ScaleType.FIT_CENTER
            contentDescription = description
            val padding = (paddingDp * density).toInt()
            setPadding(padding, padding, padding, padding)
            background = RippleDrawable(
                ColorStateList.valueOf(Color.argb(55, 255, 255, 255)),
                GradientDrawable().apply { setColor(Color.TRANSPARENT) },
                null,
            )
            isClickable = true
            setOnClickListener { onClick() }
        }
        rotatableIconViews += view
        return view
    }

    private fun settingIcon(title: String): String = when (title) {
        "Flash" -> FontAwesomeIcons.BOLT
        else -> FontAwesomeIcons.SLIDERS
    }

    /**
     * Fixed camera-style dock: mode strip above a gallery/shutter/rotate row.
     * The shutter remains the same capture entry point as before.
     */
    private fun buildCameraDock(): View {
        val density = resources.displayMetrics.density
        fun dp(value: Int) = (value * density).toInt()

        val dock = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(12), dp(8), dp(12), dp(8))
            background = GradientDrawable().apply {
                setColor(Color.argb(245, 8, 10, 13))
            }
        }
        cameraDock = dock

        val modeBar = FrameLayout(this)
        val modeRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        dockPhoto = dockModeButton("Photo", FontAwesomeIcons.CAMERA) {
            setShootModeFromDock("still")
        }
        dockVideo = dockModeButton("Video", FontAwesomeIcons.VIDEO) {
            setShootModeFromDock("movie")
        }
        modeRow.addView(dockPhoto, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, dp(34),
        ).apply { setMargins(dp(6), dp(4), dp(6), dp(4)) })
        modeRow.addView(dockVideo, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, dp(34),
        ).apply { setMargins(dp(6), dp(4), dp(6), dp(4)) })
        modeBar.addView(modeRow, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.WRAP_CONTENT,
            FrameLayout.LayoutParams.MATCH_PARENT,
            Gravity.CENTER,
        ))

        val row = FrameLayout(this)
        val gallery = dockIconButton(FontAwesomeIcons.IMAGES, Strings.t("Gallery"), 20f) {
            openingGallery = true
            startActivity(Intent(this, CameraGalleryActivity::class.java))
        }
        row.addView(gallery, FrameLayout.LayoutParams(dp(52), dp(52), Gravity.START or Gravity.CENTER_VERTICAL).apply {
            leftMargin = dp(8)
        })

        btnShutter = CameraShutterButton(this).apply {
            elevation = 10 * density
            update(shootMode, movieRecording)
            setOnClickListener { takePicture() }
        }
        row.addView(btnShutter, FrameLayout.LayoutParams(dp(84), dp(84), Gravity.CENTER))

        val rotate = dockIconButton(FontAwesomeIcons.ARROWS_ROTATE, Strings.t("Rotate view"), 20f) {
            cycleViewRotation()
        }
        row.addView(rotate, FrameLayout.LayoutParams(dp(52), dp(52), Gravity.END or Gravity.CENTER_VERTICAL).apply {
            rightMargin = dp(8)
        })

        dock.addView(modeBar, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(42),
        ))
        dock.addView(row, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(96),
        ))
        dock.addOnLayoutChangeListener { _, _, _, _, _, _, _, _, _ ->
            if (dock.height > 0 && dock.height != dockHeight) {
                dockHeight = dock.height
                applyPanelLayout()
                updateVideoInsets()
                positionZoomBar()
            }
        }
        syncDockModeUi()
        applyDockBackground()
        return dock
    }

    /** Focal-length style W/T selector floating just above the dock. */
    private fun buildZoomBar(): View {
        val density = resources.displayMetrics.density
        fun dp(value: Int) = (value * density).toInt()
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(6), dp(3), dp(6), dp(3))
            background = GradientDrawable().apply {
                cornerRadius = 15 * density
                setColor(Color.argb(112, 0, 0, 0))
                setStroke(maxOf(1, density.toInt()), Color.argb(26, 255, 255, 255))
            }
        }

        fun zoomButton(label: String, direction: String) = Button(this).apply {
            text = label
            textSize = 11f
            isAllCaps = false
            minWidth = 0; minimumWidth = 0
            minHeight = 0; minimumHeight = 0
            setPadding(dp(10), 0, dp(10), 0)
            setTextColor(Color.argb(230, 255, 255, 255))
            elevation = 0f
            stateListAnimator = null
            background = RippleDrawable(
                ColorStateList.valueOf(Color.argb(55, 255, 255, 255)),
                GradientDrawable().apply {
                    cornerRadius = 14 * density
                    setColor(Color.TRANSPARENT)
                },
                null,
            )
            setOnClickListener(null)
            setOnTouchListener { v, ev ->
                when (ev.actionMasked) {
                    MotionEvent.ACTION_DOWN -> zoom(direction, "start")
                    MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                        zoom(direction, "stop")
                        v.performClick()
                    }
                }
                true
            }
            rotatableIconViews += this
        }

        zoomChips += zoomButton("W", "out")
        zoomChips += zoomButton("T", "in")
        zoomChips.forEach { bar.addView(it, LinearLayout.LayoutParams(dp(36), dp(26))) }
        zoomBar = bar
        return bar
    }

    private fun dockModeButton(label: String, glyph: String, onClick: () -> Unit) = Button(this).apply {
        text = Strings.t(label)
        textSize = 13f
        isAllCaps = false
        minWidth = 0; minimumWidth = 0
        minHeight = 0; minimumHeight = 0
        setPadding((16 * resources.displayMetrics.density).toInt(), 0, (16 * resources.displayMetrics.density).toInt(), 0)
        tag = "dockmode"
        elevation = 0f
        stateListAnimator = null
        highlightValue(this, false)
        setFaLabel(glyph, Strings.t(label))
        setOnClickListener { onClick() }
    }

    private fun dockIconButton(
        glyph: String,
        description: String,
        glyphSize: Float,
        onClick: () -> Unit,
    ) = Button(this).apply {
        text = glyph
        typeface = FontAwesomeIcons.typeface(this@MainActivity)
        textSize = glyphSize
        includeFontPadding = false
        gravity = Gravity.CENTER
        contentDescription = description
        isAllCaps = false
        minWidth = 0; minimumWidth = 0
        minHeight = 0; minimumHeight = 0
        setPadding(0, 0, 0, 0)
        elevation = 0f
        stateListAnimator = null
        setTextColor(Color.rgb(236, 238, 242))
        background = RippleDrawable(
            ColorStateList.valueOf(Color.argb(70, 255, 213, 74)),
            GradientDrawable().apply {
                shape = GradientDrawable.OVAL
                setColor(Color.argb(214, 22, 25, 31))
                setStroke(
                    maxOf(1, resources.displayMetrics.density.toInt()),
                    Color.argb(48, 255, 255, 255),
                )
            },
            null,
        )
        setOnClickListener { onClick() }
        rotatableIconViews += this
    }

    // -- UI: barra inferior (ajustes en vivo + disparo) ---------------------------

    /**
     * Panel de control por categorias: rejilla a lo ancho bajo el monitor en
     * vertical y columna lateral en horizontal. El area de video se encoge
     * para no solaparse y cada grupo puede crecer sin saturar la pantalla.
     */
    private fun buildBottomBar(): View {
        valueRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        valueStrip = HorizontalScrollView(this).apply {
            addView(valueRow)
            visibility = View.GONE
            setBackgroundColor(Color.argb(150, 0, 0, 0))
            isHorizontalScrollBarEnabled = false
            isFillViewport = true
        }

        fun chip(group: MutableList<Button>, text: String, onClick: () -> Unit) = Button(this).apply {
            this.text = Strings.t(text)
            textSize = 12f
            isAllCaps = false
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
            gravity = Gravity.CENTER
            includeFontPadding = false
            minWidth = 0; minimumWidth = 0
            minHeight = 0; minimumHeight = 0
            setPadding((8 * resources.displayMetrics.density).toInt(), 4,
                (8 * resources.displayMetrics.density).toInt(), 4)
            tag = "chip"
            elevation = 0f
            stateListAnimator = null
            highlightValue(this, false)
            setOnClickListener { onClick() }
            group.add(this)
        }

        settings.filterNot { it.title in topSettingTitles }
            .forEach { s -> chips[s] = chip(cameraChips, Strings.t(s.title)) { toggleValueStrip(s) } }
        settings.filter { it.title in topSettingTitles }
            .forEach { s -> chips[s] = Button(this).apply { visibility = View.GONE } }
        chipEv = chip(cameraChips, "EV") { toggleEvStrip() }
        chipWb = chip(cameraChips, "WB") { toggleWbStrip() }

        // Botones de la app, en el mismo panel para que nada flote sobre
        // el monitor. Conectar: un toque conecta con lo guardado; mantener
        // pulsado edita las credenciales.
        btnVideoSource = chip(
            appChips, if (videoSource == VideoSource.HDMI) "HDMI" else "WiFi"
        ) {
            videoSource = if (videoSource == VideoSource.WIFI) VideoSource.HDMI else VideoSource.WIFI
            getPreferences(MODE_PRIVATE).edit().putInt("video_source", videoSource.ordinal).apply()
            syncVideoSourceChip()
            highlightValue(btnVideoSource, videoSource == VideoSource.HDMI)
            if (videoSource == VideoSource.HDMI &&
                checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED
            ) {
                requestPermissions(arrayOf(Manifest.permission.CAMERA), CAMERA_PERMISSION_REQUEST)
            }
            restartMonitor()
        }.apply { setFaTrailingIcon(FontAwesomeIcons.VIDEO, text.toString()) }
        highlightValue(btnVideoSource, videoSource == VideoSource.HDMI)
        btnConnect = chip(appChips, "Link") {
            when {
                directNetwork != null -> disconnectCamera()
                staConnected -> disconnectSta()
                else -> showModeDialog()
            }
        }.apply { setFaTrailingIcon(FontAwesomeIcons.WIFI, Strings.t("Link")) }
        btnConnect.setOnLongClickListener {
            showConnectDialog()
            true
        }
        btnRot = chip(viewChips, Strings.tf("Rot %d°", rotation)) { cycleViewRotation() }
        // Espejo horizontal (modo selfie): solo afecta a la vista, no a lo que graba la camara
        var btnMirror: Button? = null
        btnMirror = chip(viewChips, "Mirror") {
            mirror = !mirror
            getPreferences(MODE_PRIVATE).edit().putBoolean("mirror", mirror).apply()
            btnMirror?.let { highlightValue(it, mirror) }
        }
        highlightValue(btnMirror, mirror)
        btnGrid = chip(viewChips, Strings.tf("Grid %s", Strings.t(gridLabel()))) { cycleGrid() }
        highlightValue(btnGrid, grid != Grid.OFF)
        btnMeter = chip(viewChips, "Meter") {
            meterOn = !meterOn
            getPreferences(MODE_PRIVATE).edit().putBoolean("meter", meterOn).apply()
            highlightValue(btnMeter, meterOn)
        }
        highlightValue(btnMeter, meterOn)
        btnPeaking = chip(viewChips, Strings.tf("Peak %s", Strings.t(peakingColor.label))) {
            peakingColor = PeakingColor.entries[(peakingColor.ordinal + 1) % PeakingColor.entries.size]
            getPreferences(MODE_PRIVATE).edit().putInt("peaking_color", peakingColor.ordinal).apply()
            btnPeaking.text = Strings.tf("Peak %s", Strings.t(peakingColor.label))
            highlightValue(btnPeaking, peakingColor != PeakingColor.OFF)
        }
        highlightValue(btnPeaking, peakingColor != PeakingColor.OFF)
        btnPeakingSensitivity = chip(viewChips, Strings.tf("Peak sens %s", peakingSensitivity.shortLabel)) {
            peakingSensitivity = PeakingSensitivity.entries[
                (peakingSensitivity.ordinal + 1) % PeakingSensitivity.entries.size
            ]
            getPreferences(MODE_PRIVATE).edit()
                .putInt("peaking_sensitivity", peakingSensitivity.ordinal).apply()
            btnPeakingSensitivity.text = Strings.tf("Peak sens %s", peakingSensitivity.shortLabel)
        }
        btnHud = chip(viewChips, "HUD") {
            hudOn = !hudOn
            getPreferences(MODE_PRIVATE).edit().putBoolean("hud", hudOn).apply()
            highlightValue(btnHud, hudOn)
        }
        highlightValue(btnHud, hudOn)
        btnHudItems = chip(viewChips, "HUD items") { toggleHudItemsStrip() }
        highlightValue(btnHudItems, false)
        btnGallery = chip(appChips, "Gallery") {
            openingGallery = true
            startActivity(Intent(this, CameraGalleryActivity::class.java))
        }.apply { setFaTrailingIcon(FontAwesomeIcons.IMAGES, Strings.t("Gallery")) }
        btnGeotag = chip(appChips, "GPS") {
            val enable = !GeotagManager.isEnabled(this)
            GeotagManager.setEnabled(this, enable)
            updateGeotagChip()
            toast(if (enable) "Geotagging enabled for future photos" else "Geotagging disabled")
        }.apply { setFaTrailingIcon(FontAwesomeIcons.LOCATION, Strings.t("GPS")) }
        highlightValue(btnGeotag, GeotagManager.isEnabled(this))
        btnVolShutter = chip(appChips, "Vol shutter") {
            volumeShutterEnabled = !volumeShutterEnabled
            getPreferences(MODE_PRIVATE).edit().putBoolean("vol_shutter", volumeShutterEnabled).apply()
            highlightValue(btnVolShutter, volumeShutterEnabled)
            toast(if (volumeShutterEnabled) Strings.t("Volume-key shutter on") else Strings.t("Volume-key shutter off"))
        }.apply { setFaTrailingIcon(FontAwesomeIcons.VOLUME, Strings.t("Vol shutter")) }
        highlightValue(btnVolShutter, volumeShutterEnabled)
        chip(appChips, "Diag") { showDiagnostics() }.apply {
            setFaTrailingIcon(FontAwesomeIcons.SLIDERS, Strings.t("Diag"))
        }

        controlGrid = GridLayout(this)

        // Pestanas del panel: cambian que grupo de chips se muestra en la rejilla
        val tabRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            val pad = (4 * resources.displayMetrics.density).toInt()
            setPadding(pad, pad, pad, pad)
            background = GradientDrawable().apply {
                cornerRadius = 16 * resources.displayMetrics.density
                setColor(Color.argb(235, 30, 33, 38))
            }
        }
        val tabIcons = listOf(FontAwesomeIcons.CAMERA, FontAwesomeIcons.SLIDERS, FontAwesomeIcons.WIFI)
        listOf("Camera", "View", "App").forEachIndexed { i, name ->
            val b = Button(this).apply {
                text = name
                textSize = 12f
                isAllCaps = false
                gravity = Gravity.CENTER
                includeFontPadding = false
                minWidth = 0; minimumWidth = 0
                minHeight = 0; minimumHeight = 0
                setPadding((4 * resources.displayMetrics.density).toInt(), 0,
                    (4 * resources.displayMetrics.density).toInt(), 0)
                tag = "tab"
                elevation = 0f
                stateListAnimator = null
                setOnClickListener {
                    if (panelTab != i) {
                        panelTab = i
                        getPreferences(MODE_PRIVATE).edit().putInt("panel_tab", i).apply()
                        closeValueStrip()
                        applyPanelLayout()
                    }
                }
            }
            b.setFaLabel(tabIcons[i], Strings.t(name))
            tabButtons.add(b)
            tabRow.addView(b, LinearLayout.LayoutParams(
                0, (36 * resources.displayMetrics.density).toInt(), 1f,
            ).apply { setMargins(2, 2, 2, 2) })
        }

        panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            val padding = (8 * resources.displayMetrics.density).toInt()
            // Extra space below the grid keeps the last row clear of the panel's rounded corner.
            setPadding(padding, padding, padding, (28 * resources.displayMetrics.density).toInt())
            background = GradientDrawable().apply {
                cornerRadius = 24 * resources.displayMetrics.density
                setColor(Color.argb(238, 8, 10, 13))
                setStroke(
                    maxOf(1, resources.displayMetrics.density.toInt()),
                    Color.argb(48, 255, 255, 255),
                )
            }
            addView(tabRow, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT,
            ))
            addView(controlGrid, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT,
            ).apply {
                topMargin = (8 * resources.displayMetrics.density).toInt()
            })
        }

        // Deslizable en vertical por si en horizontal no cabe todo el panel
        panelContainer = ScrollView(this).apply {
            addView(panel)
            isVerticalScrollBarEnabled = false
        }
        panelFrame = FrameLayout(this)
        panelFrame.addView(panelContainer)
        applyPanelLayout()

        panelContainer.addOnLayoutChangeListener { _, _, _, _, _, _, _, _, _ -> updateVideoInsets() }
        applyPanelLayout()
        panelContainer.visibility = View.GONE
        return panelFrame
    }

    /** Draws the icon inline before the label. The carrier ZWSP keeps the span
     *  from covering the whole text: Layout cancels drawing of a line whose
     *  text is entirely one ReplacementSpan. Vertical metrics only grow
     *  symmetrically around the label's ink center, so CJK and Latin labels
     *  both stay optically centered (a baseline-relative extension dragged the
     *  line box below CJK ink and made the Chinese labels sit high). */
    private class InlineIconSpan(
        private val icon: Drawable,
        private val gapPx: Int,
    ) : ReplacementSpan() {
        override fun getSize(
            paint: Paint, text: CharSequence, start: Int, end: Int,
            fm: Paint.FontMetricsInt?,
        ): Int {
            if (fm != null) {
                val ink = Rect()
                paint.getTextBounds(text, 0, text.length, ink)
                val inkCenter = (ink.top + ink.bottom) / 2f
                val inkHalf = (ink.bottom - ink.top) / 2f
                val need = icon.intrinsicHeight / 2f
                if (need > inkHalf) {
                    val pad = need - inkHalf
                    fm.ascent = minOf(fm.ascent, (inkCenter - inkHalf - pad).toInt())
                    fm.descent = maxOf(fm.descent, (inkCenter + inkHalf + pad).toInt())
                }
            }
            return icon.intrinsicWidth + gapPx
        }

        override fun draw(
            canvas: Canvas, text: CharSequence, start: Int, end: Int,
            x: Float, top: Int, y: Int, bottom: Int, paint: Paint,
        ) {
            val w = icon.intrinsicWidth
            val h = icon.intrinsicHeight
            val ink = Rect()
            paint.getTextBounds(text, 0, text.length, ink)
            val centerY = y + (ink.top + ink.bottom) / 2f
            val iconTop = (centerY - h / 2f).toInt()
            icon.setBounds(x.toInt(), iconTop, x.toInt() + w, iconTop + h)
            icon.draw(canvas)
        }

        fun tint(color: Int) {
            icon.setTintList(ColorStateList.valueOf(color))
        }
    }

    /**
     * Inline icon + label, kept as one centered run.
     */
    private fun Button.setFaLabel(
        glyph: String,
        label: String,
        sizeDp: Float = 14f,
    ) {
        val density = resources.displayMetrics.density
        val icon = FontAwesomeIcons.drawable(this@MainActivity, glyph, sizeDp, currentTextColor)
        val gap = (6 * density).toInt()
        val content = SpannableString("\u200B$label")
        content.setSpan(
            InlineIconSpan(icon, gap),
            0, 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE,
        )
        text = content
    }

    /**
     * Panel chips: label on the left, icon pinned to the right edge.
     * Keeps a comfortable gap between them and padding on both sides.
     */
    private fun Button.setFaTrailingIcon(glyph: String, label: String, sizeDp: Float = 14f) {
        val density = resources.displayMetrics.density
        val icon = FontAwesomeIcons.drawable(this@MainActivity, glyph, sizeDp, currentTextColor)
        text = label
        gravity = Gravity.START or Gravity.CENTER_VERTICAL
        setCompoundDrawablesRelativeWithIntrinsicBounds(null, null, icon, null)
        compoundDrawablePadding = (6 * density).toInt()
        setPadding((14 * density).toInt(), paddingTop, (14 * density).toInt(), paddingBottom)
    }

    private fun tintFaSpans(button: Button, color: Int) {
        val content = button.text as? Spanned ?: return
        content.getSpans(0, content.length, InlineIconSpan::class.java).forEach { it.tint(color) }
    }

    private fun syncShootModeUi() {
        btnShutter.update(shootMode, movieRecording)
        syncDockModeUi()
    }

    private fun syncDockModeUi() {
        if (!::dockPhoto.isInitialized || !::dockVideo.isInitialized) return
        val movie = shootMode == "movie"
        highlightValue(dockPhoto, !movie)
        highlightValue(dockVideo, movie)
    }

    private fun setShootModeFromDock(mode: String) {
        if (shootMode == mode) return
        apiExecutor.execute {
            try {
                cancelTouchFocusBeforeSetting()
                callSettingWhenAvailable("setShootMode", JSONArray().put(mode))
                runOnUiThread {
                    shootMode = mode
                    movieRecording = false
                    syncShootModeUi()
                }
            } catch (e: Exception) {
                toast(Strings.t("Mode switch failed: use the camera's mode dial to switch between Photo and Video"))
            }
        }
    }

    private fun cycleViewRotation() {
        rotation = (rotation + 90) % 360
        getPreferences(MODE_PRIVATE).edit().putInt("rot", rotation).apply()
        if (::btnRot.isInitialized) btnRot.text = Strings.tf("Rot %d°", rotation)
        toast(Strings.tf("View rotation: %d°", rotation))
    }

    private fun togglePanelVisibility() {
        panelVisible = !panelVisible
        panelContainer.visibility = if (panelVisible) View.VISIBLE else View.GONE
        if (panelVisible) {
            closeValueStrip()
            topBar.bringToFront()
        }
        updateVideoInsets()
        panelContainer.post { updateVideoInsets() }
    }

    private fun showPanel() {
        if (panelVisible) return
        panelVisible = true
        panelContainer.visibility = View.VISIBLE
        topBar.bringToFront()
        updateVideoInsets()
        panelContainer.post { updateVideoInsets() }
    }

    private fun positionZoomBar() {
        if (!::zoomBar.isInitialized) return
        val lp = zoomBar.layoutParams as? FrameLayout.LayoutParams ?: return
        val density = resources.displayMetrics.density
        val dockInset = if (dockHeight > 0) dockHeight else (148 * density).toInt()
        lp.bottomMargin = dockInset + (8 * density).toInt()
        zoomBar.layoutParams = lp
    }

    private fun syncVideoSourceChip() {
        val label = if (videoSource == VideoSource.HDMI) "HDMI" else "WiFi"
        btnVideoSource.setFaTrailingIcon(FontAwesomeIcons.VIDEO, label)
    }

    /** The sheet frame starts below the measured top bar so it can never cover it. */
    private fun updatePanelTopMargin() {
        if (!::panelFrame.isInitialized) return
        val lp = panelFrame.layoutParams as? FrameLayout.LayoutParams ?: return
        val margin = if (::topBar.isInitialized) topBar.height else 0
        if (lp.topMargin != margin) {
            lp.topMargin = margin
            panelFrame.layoutParams = lp
        }
    }

    /** El strip de valores cuelga pegado al borde inferior del top bar (+4dp). */
    private fun updateValueStripTopMargin() {
        if (!::valueStrip.isInitialized || !::topBar.isInitialized) return
        val lp = valueStrip.layoutParams as? FrameLayout.LayoutParams ?: return
        val density = resources.displayMetrics.density
        val margin = topBar.height + (4 * density).toInt()
        if (lp.topMargin != margin) {
            lp.topMargin = margin
            valueStrip.layoutParams = lp
        }
    }

    /** El panel de ajustes se ancla arriba; el dock queda libre abajo. */
    private fun applyPanelLayout() {
        tabButtons.forEachIndexed { i, b -> highlightValue(b, i == panelTab) }
        controlGrid.removeAllViews()
        controlGrid.columnCount = 3
        val density = resources.displayMetrics.density
        tabGroups[panelTab].forEach { b ->
            (b.parent as? android.view.ViewGroup)?.removeView(b)
            controlGrid.addView(b, GridLayout.LayoutParams(
                GridLayout.spec(GridLayout.UNDEFINED),
                GridLayout.spec(GridLayout.UNDEFINED, 1f),
            ).apply {
                width = 0
                height = (48 * density).toInt()
                setMargins((6 * density).toInt(), (4 * density).toInt(), (6 * density).toInt(), (4 * density).toInt())
            })
        }
        // Let the grid size itself from the current tab: fixed heights used to
        // clip the last row when two-line labels made a row taller than expected.
        controlGrid.layoutParams = (controlGrid.layoutParams as LinearLayout.LayoutParams).apply {
            height = LinearLayout.LayoutParams.WRAP_CONTENT
        }
        panelContainer.layoutParams = FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.TOP,
        ).apply {
            topMargin = (8 * density).toInt()
            leftMargin = (8 * density).toInt()
            rightMargin = (8 * density).toInt()
        }
        updateVideoInsets()
    }

    /** Solo el dock resta espacio al liveview; el panel flota arriba sin empujarlo. */
    private fun updateVideoInsets() {
        val density = resources.displayMetrics.density
        val dockInset = if (dockHeight > 0) dockHeight else (148 * density).toInt()
        val topBarInset = (48 * density).toInt()
        hudTopInset = safeInsetTop + topBarInset
        videoTopInset = hudTopInset
        videoBottomInset = dockInset
        videoRightInset = safeInsetRight
    }

    private fun applyDockBackground() {
        if (!::cameraDock.isInitialized) return
        cameraDock.setBackgroundColor(
            if (previewIs169) Color.TRANSPARENT else Color.argb(245, 8, 10, 13)
        )
    }

    private fun effectiveRotation(): Int = (rotation - deviceRotation + 360) % 360

    private fun applyDeviceRotation() {
        val degrees = ((360 - deviceRotation) % 360).toFloat()
        rotatableIconViews.forEach { it.rotation = degrees }
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        applyPanelLayout()
        hideSystemBars()
    }

    /** Abre/cierra la tira horizontal de valores de un ajuste. Cada valor se
     *  aplica al instante y la tira permanece abierta para seguir ajustando. */
    private fun toggleValueStrip(setting: Setting) {
        if (setting.title == "Drive") {
            toggleDriveStrip(setting)
            return
        }
        if (openSetting === setting) {
            closeValueStrip()
            return
        }
        collapsePanelForValueStrip()
        setStripOwner(setting, chips[setting])
        apiExecutor.execute {
            try {
                val r = SonyCamera.call(SonyCamera.cameraEndpoint, setting.getMethod)
                val current = r.getString(0)
                val candidates = r.getJSONArray(1)
                val values = List(candidates.length()) { candidates.getString(it) }
                if (values.isEmpty()) throw CameraException(Strings.t("not available in this mode"))
                runOnUiThread { if (openSetting === setting) fillValueStrip(setting, values, current) }
            } catch (e: Exception) {
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast("${Strings.t(setting.title)}: ${e.message}")
                runOnUiThread { closeValueStrip() }
            }
        }
    }

    /** Drive usa objetos JSON, a diferencia de ISO, apertura, etc. La a6000
     *  publica que este setter no esta disponible, aunque conozca sus valores. */
    private fun toggleDriveStrip(setting: Setting) {
        if (openSetting === setting) {
            closeValueStrip()
            return
        }
        collapsePanelForValueStrip()
        setStripOwner(setting, chips[setting])
        apiExecutor.execute {
            if (shootMode == "movie") {
                toast("Drive: available only in Photo mode")
                runOnUiThread { closeValueStrip() }
                return@execute
            }
            // No usar getAvailableApiList como bloqueo: una app de camara
            // parcheada puede aceptar metodos que no anuncia en esa lista.
            if (CameraCompatibility.isA6000(SonyCamera.modelName)) {
                toast(CameraCompatibility.driveUnavailableMessage(SonyCamera.modelName))
                runOnUiThread { closeValueStrip() }
                return@execute
            }
            try {
                val state = SonyCamera.call(SonyCamera.cameraEndpoint, setting.getMethod).getJSONObject(0)
                val current = state.getString("contShootingMode")
                val candidates = state.getJSONArray("candidate")
                val values = List(candidates.length()) { candidates.getString(it) }
                if (values.isEmpty()) throw CameraException(Strings.t("not available in this mode"))
                runOnUiThread {
                    if (openSetting === setting) {
                        showValueStrip(setting, values, current) { value, view ->
                            applySetting(
                                setting.setMethod,
                                JSONObject().put("contShootingMode", value),
                            ) {
                                chips[setting]?.text = setting.chipLabel(value)
                                markSelected(view)
                            }
                        }
                    }
                }
            } catch (e: Exception) {
                val unavailable = e.message?.contains("Not Available Now", ignoreCase = true) == true
                toast(if (unavailable) {
                    CameraCompatibility.driveUnavailableMessage(SonyCamera.modelName)
                } else {
                    "Drive: ${e.message}"
                })
                runOnUiThread { closeValueStrip() }
            }
        }
    }

    private fun fillValueStrip(setting: Setting, values: List<String>, current: String) {
        showValueStrip(setting, values, current) { value, view ->
            val payload: Any = if (setting.numeric) value.toInt() else value
            applySetting(setting.setMethod, payload) {
                chips[setting]?.text = setting.chipLabel(value)
                applyHudExposureValue(setting.title, value)
                markSelected(view)
            }
        }
    }

    /** Tira horizontal generica de valores: cada toque aplica al instante. */
    private fun showValueStrip(
        owner: Any,
        values: List<String>,
        current: String,
        onPick: (value: String, view: Button) -> Unit,
    ) {
        if (openSetting != owner) return
        valueRow.removeAllViews()
        var currentView: View? = null
        values.forEach { value ->
            val b = Button(this).apply {
                text = Strings.tv(value)
                textSize = 13f
                isAllCaps = false
                maxLines = 1
                minHeight = 0
                minimumHeight = 0
                minWidth = 0
                minimumWidth = 0
                setPadding(30, 16, 30, 16)
                tag = "value"
                elevation = 0f
                stateListAnimator = null
                highlightValue(this, value == current)
                setOnClickListener { onPick(value, this) }
            }
            valueRow.addView(b, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT,
            ).apply { setMargins(6, 8, 6, 8) })
            if (value == current) currentView = b
        }
        valueStrip.visibility = View.VISIBLE
        currentView?.let { v -> valueStrip.post { valueStrip.smoothScrollTo(maxOf(0, v.left - 200), 0) } }
    }

    private fun markSelected(view: Button) {
        for (i in 0 until valueRow.childCount) {
            val child = valueRow.getChildAt(i) as Button
            highlightValue(child, child === view)
        }
    }

    private fun highlightValue(button: Button, selected: Boolean) {
        val density = resources.displayMetrics.density
        val kind = button.tag as? String
        val accent = Color.rgb(255, 213, 74)
        val fill = when {
            kind == "tab" && selected -> accent
            kind == "tab" -> Color.TRANSPARENT
            selected -> Color.argb(235, 38, 41, 47)
            else -> Color.argb(214, 18, 20, 24)
        }
        val stroke = when {
            kind == "tab" && selected -> Color.TRANSPARENT
            kind == "tab" -> Color.TRANSPARENT
            selected -> accent
            else -> Color.argb(42, 255, 255, 255)
        }
        val radius = if (kind == "value") 18f else 14f
        val content = GradientDrawable().apply {
            cornerRadius = radius * density
            setColor(fill)
            setStroke(maxOf(1, density.toInt()), stroke)
        }
        button.background = RippleDrawable(
            ColorStateList.valueOf(Color.argb(70, 255, 213, 74)),
            content,
            null,
        )
        val textColor = when {
            kind == "tab" && selected -> Color.rgb(10, 11, 14)
            selected -> accent
            else -> Color.rgb(232, 234, 239)
        }
        button.setTextColor(textColor)
        button.compoundDrawableTintList = ColorStateList.valueOf(textColor)
        tintFaSpans(button, textColor)
        button.typeface = Typeface.create("sans-serif-medium", if (selected) Typeface.BOLD else Typeface.NORMAL)
        button.alpha = 1f
    }

    private var openChipButton: Button? = null

    /** Marca el chip que tiene su menu abierto y desmarca el anterior. */
    private fun setStripOwner(owner: Any?, chip: Button?) {
        openChipButton?.let { highlightValue(it, false) }
        openSetting = owner
        openChipButton = chip
        chip?.let { highlightValue(it, true) }
        topSettingButtons.forEach { (setting, icon) ->
            setTopIconSelected(icon, owner === setting)
        }
    }

    private fun setTopIconSelected(view: View, selected: Boolean) {
        val color = if (selected) Color.rgb(255, 213, 74) else Color.rgb(236, 238, 242)
        when (view) {
            is Button -> view.setTextColor(color)
            is ImageView -> view.imageTintList = ColorStateList.valueOf(color)
        }
    }

    private fun closeValueStrip() {
        setStripOwner(null, null)
        valueStrip.visibility = View.GONE
        valueRow.removeAllViews()
    }

    /** Horizontal multi-select strip for the viewfinder HUD: pick which
     *  readouts are drawn and how the exposure values are laid out. */
    private fun toggleHudItemsStrip() {
        if (openSetting == "HUD_ITEMS") {
            closeValueStrip()
            return
        }
        collapsePanelForValueStrip()
        setStripOwner("HUD_ITEMS", btnHudItems)
        renderHudItemsStrip()
    }

    private data class HudToggle(val label: String, val key: String, var enabled: Boolean)

    private fun renderHudItemsStrip() {
        if (openSetting != "HUD_ITEMS") return
        valueRow.removeAllViews()

        fun toggleButton(item: HudToggle): Button = Button(this).apply {
            text = item.label
            tag = "value"
            textSize = 13f
            isAllCaps = false
            maxLines = 1
            minHeight = 0; minimumHeight = 0
            minWidth = 0; minimumWidth = 0
            setPadding(30, 16, 30, 16)
            elevation = 0f
            stateListAnimator = null
            highlightValue(this, item.enabled)
            setOnClickListener {
                item.enabled = !item.enabled
                getPreferences(MODE_PRIVATE).edit().putBoolean(item.key, item.enabled).apply()
                when (item.key) {
                    "hud_diag" -> hudShowDiag = item.enabled
                    "hud_iso" -> hudShowIso = item.enabled
                    "hud_shutter" -> hudShowShutter = item.enabled
                    "hud_ev" -> hudShowEv = item.enabled
                    "hud_f" -> hudShowF = item.enabled
                    "hud_expo_big" -> hudExpoBig = item.enabled
                }
                highlightValue(this, item.enabled)
            }
        }

        val items = listOf(
            HudToggle(Strings.t("Diag row"), "hud_diag", hudShowDiag),
            HudToggle(Strings.t("ISO"), "hud_iso", hudShowIso),
            HudToggle(Strings.t("Shutter"), "hud_shutter", hudShowShutter),
            HudToggle(Strings.t("EV"), "hud_ev", hudShowEv),
            HudToggle(Strings.t("Aperture"), "hud_f", hudShowF),
            HudToggle(Strings.t("Big values"), "hud_expo_big", hudExpoBig),
        )
        items.forEach { item ->
            valueRow.addView(toggleButton(item), LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT,
            ).apply { setMargins(6, 8, 6, 8) })
        }
        valueStrip.visibility = View.VISIBLE
    }

    /** La compensacion EV va por indices de paso (1/3 o 1/2 EV por paso). */
    private fun toggleEvStrip() {
        if (openSetting == "EV") {
            closeValueStrip()
            return
        }
        collapsePanelForValueStrip()
        setStripOwner("EV", chipEv)
        apiExecutor.execute {
            try {
                val r = SonyCamera.call(SonyCamera.cameraEndpoint, "getAvailableExposureCompensation")
                val current = r.getInt(0)
                val max = r.getInt(1)
                val min = r.getInt(2)
                val stepEv = if (r.getInt(3) == 2) 0.5 else 1.0 / 3.0
                val steps = (min..max).toList()
                val labels = steps.map { String.format("%+.1f", it * stepEv) }
                runOnUiThread {
                    showValueStrip("EV", labels, String.format("%+.1f", current * stepEv)) { label, view ->
                        applySetting("setExposureCompensation", steps[labels.indexOf(label)]) {
                            chipEv.text = "$label EV"
                            hudEv = label
                            markSelected(view)
                        }
                    }
                }
            } catch (e: Exception) {
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast(Strings.tf("EV: %s", e.message ?: ""))
                runOnUiThread { closeValueStrip() }
            }
        }
    }

    /** El balance de blancos usa objetos {whiteBalanceMode: ...} en la API. */
    private fun toggleWbStrip() {
        if (openSetting == "WB") {
            closeValueStrip()
            return
        }
        collapsePanelForValueStrip()
        setStripOwner("WB", chipWb)
        apiExecutor.execute {
            try {
                val r = SonyCamera.call(SonyCamera.cameraEndpoint, "getAvailableWhiteBalance")
                val current = r.getJSONObject(0).getString("whiteBalanceMode")
                val cand = r.getJSONArray(1)
                val modes = List(cand.length()) { cand.getJSONObject(it).getString("whiteBalanceMode") }
                runOnUiThread {
                    showValueStrip("WB", modes, current) { mode, view ->
                        apiExecutor.execute {
                            try {
                                cancelTouchFocusBeforeSetting()
                                // Para "Color Temperature" hace falta un kelvin: 5500 por defecto
                                val temp = mode == "Color Temperature"
                                callSettingWhenAvailable(
                                    "setWhiteBalance",
                                    JSONArray().put(mode).put(temp).put(if (temp) 5500 else 0),
                                )
                                runOnUiThread {
                                    chipWb.text = "${Strings.t("WB")} ${Strings.tv(mode.removeSuffix(" WB"))}"
                                    markSelected(view)
                                }
                            } catch (e: Exception) {
                                if (isCameraBusyError(e)) toastCameraBusy()
                                else toast(Strings.tf("WB: %s", e.message ?: ""))
                            }
                        }
                    }
                }
            } catch (e: Exception) {
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast(Strings.tf("WB: %s", e.message ?: ""))
                runOnUiThread { closeValueStrip() }
            }
        }
    }

    /** Zoom motorizado: mantener pulsado para acercar/alejar. */
    private fun zoom(direction: String, movement: String) {
        apiExecutor.execute {
            runCatching {
                SonyCamera.call(
                    SonyCamera.cameraEndpoint, "actZoom",
                    JSONArray().put(direction).put(movement),
                )
            }.onFailure {
                if (movement == "start") toast("Zoom: requires a power zoom lens")
            }
        }
    }

    private fun applySetting(setMethod: String, value: Any, onOk: () -> Unit) {
        apiExecutor.execute {
            try {
                cancelTouchFocusBeforeSetting()
                callSettingWhenAvailable(setMethod, JSONArray().put(value))
                runOnUiThread(onOk)
            } catch (e: Exception) {
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast(Strings.tf("Error: %s", e.message ?: ""))
            }
        }
    }

    /** Sony bloquea temporalmente ISO, WB, modo, etc. mientras sigue activo el
     * enfoque tactil. Se cancela antes de cambiar un ajuste y se tolera el breve
     * estado de transicion que algunos modelos notifican como error 1. */
    private fun cancelTouchFocusBeforeSetting() {
        if (!touchFocusActive) return
        runCatching { callSettingWhenAvailable("cancelTouchAFPosition") }
        touchFocusActive = false
    }

    private fun callSettingWhenAvailable(method: String, params: JSONArray = JSONArray()): JSONArray {
        val delaysMs = longArrayOf(150, 300, 600)
        for (attempt in 0..delaysMs.size) {
            try {
                return SonyCamera.call(SonyCamera.cameraEndpoint, method, params)
            } catch (e: CameraException) {
                val temporarilyBusy = e.message?.contains("[1] Not Available Now", ignoreCase = true) == true
                if (!temporarilyBusy || attempt == delaysMs.size) throw e
                SystemClock.sleep(delaysMs[attempt])
            }
        }
        throw CameraException("$method failed")
    }

    /** Espeja ISO/obturador/F para la linea HUD de exposicion (raw, sin formato). */
    private fun applyHudExposureValue(title: String, raw: String) {
        when (title) {
            "ISO" -> hudIso = raw
            "Shutter" -> hudShutter = raw
            "Aperture" -> hudF = raw
        }
    }

    /** Actualiza las etiquetas de los chips con los valores actuales de la camara. */
    private fun refreshChips() {        apiExecutor.execute {
            val currentByTitle = mutableMapOf<String, String>()
            settings.forEach { setting ->
                runCatching {
                    val result = SonyCamera.call(
                        SonyCamera.cameraEndpoint, setting.currentMethod,
                    )
                    currentByTitle[setting.title] = if (setting.title == "Drive") {
                        result.getJSONObject(0).getString("contShootingMode")
                    } else {
                        result.get(0).toString()
                    }
                }
            }
            settings.forEach { s ->
                if (!currentByTitle.containsKey(s.title)) {
                    runCatching {
                        val result = SonyCamera.call(
                            SonyCamera.cameraEndpoint, s.getMethod,
                        )
                        currentByTitle[s.title] = if (s.title == "Drive") {
                            result.getJSONObject(0).getString("contShootingMode")
                        } else {
                            result.get(0).toString()
                        }
                    }
                }
            }
            runOnUiThread {
                settings.forEach { s ->
                    currentByTitle[s.title]?.let {
                        chips[s]?.text = s.chipLabel(it)
                        applyHudExposureValue(s.title, it)
                    }
                }
            }
            runCatching {
                val r = SonyCamera.call(SonyCamera.cameraEndpoint, "getAvailableExposureCompensation")
                evStepIndex = r.getInt(3)
                val stepEv = if (evStepIndex == 2) 0.5 else 1.0 / 3.0
                val label = String.format("%+.1f EV", r.getInt(0) * stepEv)
                hudEv = String.format("%+.1f", r.getInt(0) * stepEv)
                runOnUiThread { chipEv.text = label }
            }
            runCatching {
                val mode = SonyCamera.call(SonyCamera.cameraEndpoint, "getAvailableWhiteBalance")
                    .getJSONObject(0).getString("whiteBalanceMode")
                runOnUiThread { chipWb.text = "${Strings.t("WB")} ${Strings.tv(mode.removeSuffix(" WB"))}" }
            }
            runCatching {
                val mode = SonyCamera.call(SonyCamera.cameraEndpoint, "getAvailableShootMode").getString(0)
                shootMode = mode
                runOnUiThread { syncShootModeUi() }
            }
            applyCapabilities()
        }
    }

    /**
     * Mantiene una sola espera notificativa. Sony documenta que getEvent(true)
     * despierta tanto por llamadas remotas como por controles fisicos.
     */
    private fun startCameraEventListener(generation: Int) {
        if (!eventListenerRunning.compareAndSet(false, true)) return
        synchronized(captureEventLock) { lastCameraStatus = null }
        eventExecutor.execute {
            var version = "1.1"
            try {
                while (isSessionActive(generation) && !Thread.currentThread().isInterrupted) {
                    try {
                        val events = SonyCamera.call(
                            SonyCamera.cameraEndpoint, "getEvent", JSONArray().put(true),
                            version = version, readTimeoutMs = 65_000, eventWait = true,
                        )
                        if (isSessionActive(generation)) handleCameraEvents(events)
                    } catch (_: Exception) {
                        if (!isSessionActive(generation)) break
                        // getEvent 1.0 conserva long polling y cubre modelos que
                        // no anuncian la extension 1.1.
                        if (version == "1.1") version = "1.0" else SystemClock.sleep(500)
                    }
                }
            } finally {
                eventListenerRunning.set(false)
                if (active) startCameraEventListener(sessionGeneration.get())
            }
        }
    }

    private fun handleCameraEvents(result: JSONArray) {
        val objects = mutableListOf<JSONObject>()
        fun collect(value: Any?) {
            when (value) {
                is JSONObject -> objects += value
                is JSONArray -> for (i in 0 until value.length()) collect(value.opt(i))
            }
        }
        collect(result)

        val labels = mutableMapOf<Setting, String>()
        val keys = mapOf(
            "currentIsoSpeedRate" to "ISO",
            "currentShutterSpeed" to "Shutter",
            "currentFNumber" to "Aperture",
            "currentFocusMode" to "Focus",
            "currentContShootingMode" to "Drive",
            "currentFlashMode" to "Flash",
            "currentSelfTimer" to "Timer",
        )
        var evLabel: String? = null
        var wbLabel: String? = null
        var modeChanged = false
        var zoomPosition: Int? = null

        objects.forEach { event ->
            event.optString("cameraStatus").takeIf { it.isNotBlank() }?.let(::handleCameraStatus)
            keys.forEach { (key, title) ->
                if (event.has(key) && !event.isNull(key)) {
                    settings.firstOrNull { it.title == title }?.let { setting ->
                        labels[setting] = setting.chipLabel(event.get(key).toString())
                        applyHudExposureValue(setting.title, event.get(key).toString())
                    }
                }
            }
            if (event.has("currentExposureCompensation")) {
                if (event.has("stepIndexOfExposureCompensation")) {
                    evStepIndex = event.optInt("stepIndexOfExposureCompensation", evStepIndex)
                }
                val step = if (evStepIndex == 2) 0.5 else 1.0 / 3.0
                evLabel = String.format("%+.1f EV", event.optInt("currentExposureCompensation") * step)
                hudEv = String.format("%+.1f", event.optInt("currentExposureCompensation") * step)
            }
            val wb = event.optString("currentWhiteBalanceMode")
            if (wb.isNotBlank()) {
                wbLabel = Strings.t("WB") + " " + Strings.tv(wb.removeSuffix(" WB"))
            }
            val mode = event.optString("currentShootMode")
            if (mode.isNotBlank() && mode != shootMode) {
                shootMode = mode
                modeChanged = true
            }
            if (event.has("zoomPosition")) zoomPosition = event.optInt("zoomPosition")
        }

        zoomPosition?.let { pct ->
            val mm = 16.0 * Math.pow(50.0 / 16.0, pct / 100.0)
            zoomText = "Zoom %d%%  ~%.0f mm".format(pct, mm)
            zoomTextUntil = SystemClock.elapsedRealtime() + 2500
        }
        if (labels.isNotEmpty() || evLabel != null || wbLabel != null || modeChanged) {
            runOnUiThread {
                labels.forEach { (setting, label) -> chips[setting]?.text = label }
                evLabel?.let { chipEv.text = it }
                wbLabel?.let { chipWb.text = it }
                if (modeChanged) syncShootModeUi()
            }
        }
    }

    private fun handleCameraStatus(status: String) {
        var recordPhysicalCapture = false
        synchronized(captureEventLock) {
            val previous = lastCameraStatus
            if (status == previous) return
            val wasCapturing = previous == "StillCapturing" || previous == "StillSaving"
            when (status) {
                "StillCapturing", "StillSaving" -> {
                    capturing = true
                    if (!wasCapturing) {
                        val pendingAppShot = System.currentTimeMillis() - appCapturePendingAt in 0..30_000
                        if (pendingAppShot) appCapturePendingAt = 0L else recordPhysicalCapture = true
                    }
                }
                "IDLE" -> {
                    capturing = false
                    if (wasCapturing) appCapturePendingAt = 0L
                }
            }
            lastCameraStatus = status
        }
        if (recordPhysicalCapture) GeotagManager.recordCapture(applicationContext)
    }

    /** Esconde lo que esta camara no soporta (galeria, zoom motorizado...). */
    private fun applyCapabilities() {
        val showGallery = SonyCamera.supports("setCameraFunction")
        val showZoom = SonyCamera.supports("actZoom")
        runOnUiThread {
            btnGallery.visibility = if (showGallery) View.VISIBLE else View.GONE
            zoomChips.forEach { it.visibility = if (showZoom) View.VISIBLE else View.GONE }
            if (::zoomBar.isInitialized) zoomBar.visibility = if (showZoom) View.VISIBLE else View.GONE
        }
    }

    /** Informe de la camara conectada, pensado para que testers lo compartan. */
    private fun showDiagnostics() {
        toast("Reading camera info...")
        apiExecutor.execute {
            val report = SonyCamera.diagnostics()
            runOnUiThread {
                showTrackedDialog(
                    AlertDialog.Builder(this)
                        .setTitle(SonyCamera.modelName ?: Strings.t("Camera diagnostics"))
                        .setMessage(report)
                        .setPositiveButton(Strings.t("Share")) { _, _ ->
                            startActivity(Intent.createChooser(
                                Intent(Intent.ACTION_SEND)
                                    .setType("text/plain")
                                    .putExtra(Intent.EXTRA_TEXT, report),
                                Strings.t("Share diagnostics"),
                            ))
                        }
                        .setNeutralButton(Strings.t("Copy")) { _, _ ->
                            val clipboard = getSystemService(android.content.ClipboardManager::class.java)
                            clipboard.setPrimaryClip(
                                android.content.ClipData.newPlainText("diagnostics", report)
                            )
                            toast("Copied")
                        }
                        .setNegativeButton(Strings.t("Close"), null)
                )
            }
        }
    }

    private fun takePicture() {
        if (shootMode == "movie") {
            // En modo video el disparador inicia/detiene la grabacion
            apiExecutor.execute {
                try {
                    if (movieRecording) {
                        SonyCamera.call(SonyCamera.cameraEndpoint, "stopMovieRec")
                        movieRecording = false
                        toast("Recording stopped")
                    } else {
                        SonyCamera.call(SonyCamera.cameraEndpoint, "startMovieRec")
                        movieRecording = true
                        toast("Recording...")
                    }
                    runOnUiThread { syncShootModeUi() }
                } catch (e: Exception) {
                    if (isCameraBusyError(e)) toastCameraBusy()
                    else toast(Strings.tf("Video: %s", e.message ?: ""))
                }
            }
            return
        }
        capturing = true
        synchronized(captureEventLock) { appCapturePendingAt = System.currentTimeMillis() }
        GeotagManager.recordCapture(applicationContext)
        apiExecutor.execute {
            try {
                SonyCamera.call(SonyCamera.cameraEndpoint, "actTakePicture")
                toast("Photo taken")
            } catch (e: Exception) {
                synchronized(captureEventLock) { appCapturePendingAt = 0L }
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast(Strings.tf("Shutter: %s", e.message ?: ""))
            } finally {
                capturing = false
            }
        }
    }

    // -- conexion WiFi integrada ---------------------------------------------------

    private fun showConnectDialog() {
        val prefs = getPreferences(MODE_PRIVATE)
        val ssidInput = EditText(this).apply {
            hint = Strings.t("SSID (shown on the camera screen)")
            setText(prefs.getString("ssid", "DIRECT-kbE0:ILCE-6000"))
        }
        val passInput = EditText(this).apply {
            hint = Strings.t("Password")
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
            setText(prefs.getString("pass", ""))
        }
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 24, 48, 8)
            addView(ssidInput)
            addView(passInput)
        }
        showTrackedDialog(
            AlertDialog.Builder(this)
                .setTitle(Strings.t("Connect to camera"))
                .setMessage(
                    Strings.t("The SSID and password are shown on the camera screen " +
                    "when entering 'Ctrl w/ Smartphone'. You only need to type them once.")
                )
                .setView(box)
                .setPositiveButton(Strings.t("Connect")) { _, _ ->
                    val ssid = ssidInput.text.toString().trim()
                    val pass = passInput.text.toString()
                    prefs.edit().putString("ssid", ssid).putString("pass", pass).apply()
                    if (ssid.startsWith("DIRECT-00000")) {
                        // Director-00000… is an internal label that the camera
                        // uses when it joined an existing Wi-Fi network (STA),
                        // not a Wi-Fi the phone should join.
                        showStaDialog()
                        return@setPositiveButton
                    }
                    connectDirect(ssid, pass)
                }
                .setNegativeButton(Strings.t("Cancel"), null)
        )
    }

    /** Warns that DIRECT-00000 names come from STA mode and opens IP entry. */
    private fun showStaDialog() {
        val prefs = getPreferences(MODE_PRIVATE)
        val ipInput = EditText(this).apply {
            hint = Strings.t("Camera IP shown in password field")
            inputType = InputType.TYPE_CLASS_TEXT
            setText(prefs.getString("staIp", ""))
        }
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 24, 48, 8)
            addView(ipInput)
        }
        showTrackedDialog(
            AlertDialog.Builder(this)
                .setTitle(Strings.t("Direct LAN connection"))
                .setMessage(
                    Strings.t("The camera joined an existing Wi-Fi network (its screens " +
                    "show DIRECT-00000... as an internal label). Type the IP address that " +
                    "appears in the password field on the camera screen, or leave the " +
                    "field empty to search automatically.")
                )
                .setView(box)
                .setPositiveButton(Strings.t("Connect")) { _, _ ->
                    val ip = ipInput.text.toString().trim()
                    prefs.edit().putString("staIp", ip).apply()
                    btnConnect.text = Strings.t("Linking")
                    apiExecutor.execute {
                        val ok = if (ip.isEmpty()) {
                            SonyCamera.locate()
                        } else {
                            SonyCamera.useStaHost(ip)
                            SonyCamera.locate()
                        }
                        runOnUiThread {
                            staConnected = ok
                            btnConnect.text = if (ok) Strings.t("Unlink") else Strings.t("Link")
                            if (!ok) toast(Strings.t("Camera not found"))
                        }
                    }
                }
                .setNegativeButton(Strings.t("Cancel"), null)
        )
    }

    private fun showModeDialog() {
        val radioGroup = RadioGroup(this).apply { orientation = RadioGroup.VERTICAL }
        val rbSta = RadioButton(this).apply {
            id = 1001
            text = Strings.t("STA (same Wi-Fi network, enter IP)")
        }
        val rbP2p = RadioButton(this).apply {
            id = 1002
            text = Strings.t("P2P (join the camera's own Wi-Fi)")
        }
        radioGroup.addView(rbSta)
        radioGroup.addView(rbP2p)
        // P2P (Wi-Fi Direct) es el modo de la app de Sony sin parchear: es el
        // valor por defecto; despues se recuerda el ultimo modo usado.
        val prefs = getPreferences(MODE_PRIVATE)
        if (prefs.getString("netMode", "p2p") == "sta") rbSta.isChecked = true else rbP2p.isChecked = true
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 24, 48, 8)
            addView(radioGroup)
        }
        showTrackedDialog(
            AlertDialog.Builder(this)
                .setTitle(Strings.t("Select connection mode"))
                .setMessage(
                    Strings.t("Check the camera screen: an IP address in the password " +
                    "field means LAN mode; a Wi-Fi password means direct mode.")
                )
                .setView(box)
                .setPositiveButton(Strings.t("Connect")) { _, _ ->
                    if (radioGroup.checkedRadioButtonId == 1002) {
                        prefs.edit().putString("netMode", "p2p").apply()
                        SonyCamera.useStaHost(null)
                        // Como antes: con credenciales guardadas se conecta directamente
                        // (pulsacion larga en Connect para cambiarlas).
                        val ssid = prefs.getString("ssid", "") ?: ""
                        val pass = prefs.getString("pass", "") ?: ""
                        if (pass.isEmpty() || ssid.startsWith("DIRECT-00000")) showConnectDialog()
                        else connectDirect(ssid, pass)
                    } else {
                        prefs.edit().putString("netMode", "sta").apply()
                        showStaDialog()
                    }
                }
                .setNegativeButton(Strings.t("Cancel"), null)
        )
    }

    /** Conecta a la red local de la camara usando la API adecuada del sistema. */
    private fun connectDirect(ssid: String, pass: String) {
        if (ssid.isEmpty()) {
            toast(Strings.t("Missing SSID"))
            showConnectDialog()
            return
        }
        if (pass.length !in 8..63) {
            // WPA2 exige 8-63 caracteres; la red de la camara siempre tiene clave
            toast(Strings.t("The password is shown on the camera screen (8+ characters)"))
            showConnectDialog()
            return
        }

        if (!hasWifiPermission()) {
            pendingWifiCredentials = ssid to pass
            requestPermissions(arrayOf(requiredWifiPermission()), WIFI_PERMISSION_REQUEST)
            return
        }

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            connectDirectModern(ssid, pass)
        } else {
            connectDirectLegacy(ssid, pass)
        }
    }

    private fun requiredWifiPermission(): String =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            Manifest.permission.NEARBY_WIFI_DEVICES
        } else {
            Manifest.permission.ACCESS_FINE_LOCATION
        }

    private fun hasWifiPermission(): Boolean =
        Build.VERSION.SDK_INT < Build.VERSION_CODES.Q ||
            checkSelfPermission(requiredWifiPermission()) == PackageManager.PERMISSION_GRANTED

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray,
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == GeotagManager.PERMISSION_REQUEST) {
            if (grantResults.any { it == PackageManager.PERMISSION_GRANTED }) {
                GeotagManager.start(applicationContext)
                toast(Strings.t("Geotagging enabled for future photos"))
            } else {
                GeotagManager.setEnabled(this, false)
                toast(Strings.t("Location permission is required for geotagging"))
            }
            updateGeotagChip()
            return
        }
        if (requestCode == CAMERA_PERMISSION_REQUEST) {
            if (grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED) {
                toast(Strings.t("HDMI capture enabled"))
                restartMonitor()
            } else {
                videoSource = VideoSource.WIFI
                getPreferences(MODE_PRIVATE).edit().putInt("video_source", videoSource.ordinal).apply()
                if (::btnVideoSource.isInitialized) {
                    syncVideoSourceChip()
                    highlightValue(btnVideoSource, false)
                }
                toast(Strings.t("Camera permission is required for the HDMI capture device"))
                restartMonitor()
            }
            return
        }
        if (requestCode != WIFI_PERMISSION_REQUEST) return
        val credentials = pendingWifiCredentials
        pendingWifiCredentials = null
        if (grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED && credentials != null) {
            connectDirect(credentials.first, credentials.second)
        } else {
            toast(Strings.t("WiFi permission is required to connect to the camera"))
        }
    }

    private fun updateGeotagChip() {
        if (!::btnGeotag.isInitialized) return
        val enabled = GeotagManager.isEnabled(this)
        btnGeotag.setFaTrailingIcon(FontAwesomeIcons.LOCATION, Strings.t("GPS"))
        highlightValue(btnGeotag, enabled)
    }

    /** Android 10+: conexion local aprobada mediante el dialogo seguro del sistema. */
    private fun connectDirectModern(ssid: String, pass: String) {
        val wifi = applicationContext.getSystemService(WifiManager::class.java)
        if (!wifi.isWifiEnabled) {
            toast(Strings.t("Enable WiFi and try again"))
            return
        }

        directCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        directNetwork = null
        connectivity.bindProcessToNetwork(null)

        val specifier = WifiNetworkSpecifier.Builder()
            .setSsid(ssid)
            .setWpa2Passphrase(pass)
            .build()
        val request = NetworkRequest.Builder()
            .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
            .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .setNetworkSpecifier(specifier)
            .build()

        btnConnect.text = Strings.t("Linking")
        val callback = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) {
                directNetwork = network
                connectivity.bindProcessToNetwork(network)
                apiExecutor.execute {
                    val ok = SonyCamera.locate()
                    runOnUiThread {
                        btnConnect.text = if (ok) Strings.t("Unlink") else Strings.t("Linking")
                        if (!ok) toast(Strings.t("Connected WiFi, but the camera did not respond"))
                    }
                }
            }

            override fun onUnavailable() {
                directNetwork = null
                runOnUiThread {
                    btnConnect.text = Strings.t("Link")
                    toast(Strings.t("Camera WiFi connection was cancelled or unavailable"))
                }
            }

            override fun onLost(network: Network) {
                if (directNetwork == network) directNetwork = null
                connectivity.bindProcessToNetwork(null)
                runOnUiThread { btnConnect.text = Strings.t("Link") }
            }
        }
        directCallback = callback
        connectivity.requestNetwork(request, callback)
    }

    /** Android 7-9: conexion mediante WifiManager, requerido por esas versiones. */
    @Suppress("DEPRECATION")
    private fun connectDirectLegacy(ssid: String, pass: String) {
        val wifi = applicationContext.getSystemService(WifiManager::class.java)
        if (!wifi.isWifiEnabled) {
            wifi.isWifiEnabled = true
        }

        val prefs = getPreferences(MODE_PRIVATE)
        val quotedSsid = "\"$ssid\""
        var netId = prefs.getInt("netId_$quotedSsid", -1)
        if (netId < 0) {
            val conf = WifiConfiguration().apply {
                SSID = quotedSsid
                preSharedKey = "\"$pass\""
            }
            netId = wifi.addNetwork(conf)
            if (netId < 0) {
                toast(Strings.t("Could not register the network (forget the camera WiFi in Settings > WiFi and retry)"))
                return
            }
            prefs.edit().putInt("netId_$quotedSsid", netId).apply()
        }

        btnConnect.text = Strings.t("Linking")
        toast(Strings.tf("Connecting to %s...", ssid))
        wifi.disconnect()
        if (!wifi.enableNetwork(netId, true)) {
            // el netId guardado puede haber caducado: reintentar limpio
            prefs.edit().remove("netId_$quotedSsid").apply()
            toast(Strings.t("Retrying network registration..."))
            connectDirect(ssid, pass)
            return
        }
        wifi.reconnect()
        watchForCameraNetwork()
    }

    /** Modo STA: olvida la IP manual; la red del movil no se toca. */
    private fun disconnectSta() {
        staConnected = false
        SonyCamera.useStaHost(null)
        btnConnect.text = Strings.t("Link")
        toast(Strings.t("Camera disconnected"))
    }

    /** Suelta la WiFi de la camara y deja al movil volver a su red anterior. */
    @Suppress("DEPRECATION")
    private fun disconnectCamera() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            directCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
            directCallback = null
            directNetwork = null
            connectivity.bindProcessToNetwork(null)
            btnConnect.text = Strings.t("Link")
            toast(Strings.t("Camera disconnected"))
            return
        }

        val wifi = applicationContext.getSystemService(WifiManager::class.java)
        val ssid = getPreferences(MODE_PRIVATE).getString("ssid", "") ?: ""
        val netId = getPreferences(MODE_PRIVATE).getInt("netId_\"$ssid\"", -1)
        if (netId >= 0) wifi.disableNetwork(netId)  // evitar que se reenganche sola
        wifi.disconnect()
        wifi.reconnect()
        directCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        directCallback = null
        directNetwork = null
        connectivity.bindProcessToNetwork(null)
        btnConnect.text = Strings.t("Link")
        toast(Strings.t("Camera disconnected"))
    }

    /** Actualiza el boton cuando la WiFi de la camara este realmente arriba. */
    private fun watchForCameraNetwork() {
        directCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        val callback = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) {
                directNetwork = network
                connectivity.bindProcessToNetwork(network)
                // La WiFi disponible puede ser aun la de casa: confirmar que
                // de verdad se llega a la camara antes de dar el OK.
                apiExecutor.execute {
                    val ok = SonyCamera.locate()
                    runOnUiThread { btnConnect.text = if (ok) Strings.t("Unlink") else Strings.t("Linking") }
                }
            }

            override fun onLost(network: Network) {
                if (directNetwork == network) directNetwork = null
                runOnUiThread { btnConnect.text = Strings.t("Link") }
            }
        }
        directCallback = callback
        connectivity.requestNetwork(
            NetworkRequest.Builder()
                .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                .build(),
            callback,
        )
    }

    // -- enfoque tactil --------------------------------------------------------------

    private fun onSurfaceTouch(v: View, ev: MotionEvent): Boolean {
        if (ev.action != MotionEvent.ACTION_DOWN) return true
        if (openSetting != null) {
            closeValueStrip()  // tocar la imagen cierra la tira de valores
            return true
        }
        val r = lastFitRect
        if (r.isEmpty || !r.contains(ev.x, ev.y)) return true
        // Deshacer espejo y rotacion del render para que el punto caiga donde se toco
        var u = (ev.x - r.left) / r.width()
        val w = (ev.y - r.top) / r.height()
        if (mirror) u = 1 - u
        val (fx, fy) = when (effectiveRotation()) {
            90 -> w to 1 - u
            180 -> 1 - u to 1 - w
            270 -> 1 - w to u
            else -> u to w
        }
        if (!SonyCamera.supports("setTouchAFPosition")) return true
        val xPct = fx * 100.0
        val yPct = fy * 100.0
        focusMarker = ev.x to ev.y
        focusMarkerUntil = SystemClock.elapsedRealtime() + 1500
        apiExecutor.execute {
            try {
                SonyCamera.call(
                    SonyCamera.cameraEndpoint, "setTouchAFPosition",
                    JSONArray().put(xPct).put(yPct),
                )
                touchFocusActive = true
            } catch (e: Exception) {
                touchFocusActive = false
                if (isCameraBusyError(e)) toastCameraBusy()
                else toast(Strings.tf("Focus: %s", e.message ?: ""))
            }
        }
        v.performClick()
        return true
    }

    private fun toast(message: String?) {
        runOnUiThread { Toast.makeText(this, Strings.t(message ?: "error"), Toast.LENGTH_SHORT).show() }
    }

    /** Sony marca camara ocupada con "Not Available Now" (a veces sin espacios). */
    private fun isCameraBusyError(e: Exception): Boolean =
        e.message?.replace(" ", "")?.contains("notavailablenow", ignoreCase = true) == true

    private fun toastCameraBusy() {
        toast(Strings.t("The camera is not available now. Wait a moment or check the camera's mode dial."))
    }

    /** La tira de valores flota bajo el top bar y taparia la rejilla del panel:
     *  cerrar el panel al abrir cualquier tira, igual que hace HUD items. */
    private fun collapsePanelForValueStrip() {
        if (panelVisible) {
            panelVisible = false
            panelContainer.visibility = View.GONE
            updateVideoInsets()
        }
    }

    // -- bucle principal (hilo propio, nunca bloquea la UI) ---------------------------

    private fun monitorLoop(generation: Int) {
        while (isSessionActive(generation)) {
            try {
                if (videoSource == VideoSource.HDMI) {
                    if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                        drawMessage(Strings.t("HDMI capture needs camera permission..."))
                        SystemClock.sleep(500)
                        continue
                    }
                    connectControlsForHdmi(generation)
                    streamUvcAndRender(generation)
                    continue
                }
                drawMessage(Strings.t("Waiting for camera WiFi...\n(Link button in the settings panel)"), true)
                bindToWifi()
                drawMessage(Strings.t("Connecting to the camera..."), true)
                if (!SonyCamera.locate()) {
                    throw CameraException(Strings.t("Camera not found on this WiFi"))
                }
                val url = SonyCamera.startLiveview(SonyCamera.cameraEndpoint)
                if (!isSessionActive(generation)) return
                refreshChips()
                startCameraEventListener(generation)
                streamAndRender(url, generation)
            } catch (e: InterruptedException) {
                return
            } catch (e: Exception) {
                if (!isSessionActive(generation)) return
                drawMessage(Strings.tf("Error: %s\nRetrying...", e.message ?: e.javaClass.simpleName))
                SystemClock.sleep(2000)
            }
        }
    }

    /** La imagen llega por HDMI, pero los ajustes y eventos siguen usando la
     * API WiFi de Sony. Un fallo WiFi nunca detiene la previsualizacion UVC. */
    private fun connectControlsForHdmi(generation: Int) {
        apiExecutor.execute {
            while (isSessionActive(generation) && videoSource == VideoSource.HDMI) {
                val connected = runCatching {
                    bindToWifi()
                    SonyCamera.locate()
                }.getOrDefault(false)
                if (connected && isSessionActive(generation)) {
                    refreshChips()
                    startCameraEventListener(generation)
                    return@execute
                }
                SystemClock.sleep(3000)
            }
        }
    }

    private fun streamUvcAndRender(generation: Int) {
        val source = UvcVideoSource(applicationContext, uvcPreviewSink)
        source.start()
        if (!registerUvcSource(source, generation)) {
            source.destroy()
            return
        }

        var bitmap: Bitmap? = null
        var fps = 0f
        var fpsWindowStart = SystemClock.elapsedRealtime()
        var fpsWindowCount = 0
        var lastFrameAt = fpsWindowStart
        var exposure: Exposure? = null
        var lastMeterAt = 0L
        val peakingProcessor = FocusPeakingProcessor()
        var peakingOverlay: Bitmap? = null
        var lastPeakingAt = 0L

        try {
            while (isSessionActive(generation) && videoSource == VideoSource.HDMI) {
                val frame = source.awaitFrame(250)
                val now = SystemClock.elapsedRealtime()
                if (frame == null) {
                    val stalled = now - lastFrameAt
                    val alert = if (stalled > 1200) source.status else null
                    drawFrame(bitmap, alert, fps, -1, source.framesDropped, exposure, peakingOverlay)
                    continue
                }

                val previous = bitmap
                bitmap = frame.bitmap
                fpsWindowCount++
                lastFrameAt = now
                if (now - fpsWindowStart >= 1000) {
                    fps = fpsWindowCount * 1000f / (now - fpsWindowStart)
                    fpsWindowStart = now
                    fpsWindowCount = 0
                }

                exposure = when {
                    !meterOn -> null
                    now - lastMeterAt >= 150 -> {
                        lastMeterAt = now
                        computeExposure(bitmap)
                    }
                    else -> exposure
                }
                peakingOverlay = when {
                    peakingColor == PeakingColor.OFF -> null
                    now - lastPeakingAt >= 120 -> {
                        lastPeakingAt = now
                        peakingProcessor.compute(bitmap, peakingColor, peakingSensitivity)
                    }
                    else -> peakingOverlay
                }
                drawFrame(
                    bitmap, null, fps, now - frame.receivedAtMs, source.framesDropped,
                    exposure, peakingOverlay,
                )
                previous?.takeIf { it !== bitmap }?.recycle()
            }
        } finally {
            bitmap?.recycle()
            source.destroy()
            clearUvcSource(source)
        }
    }

    private fun bindToWifi() {
        // Con conexion integrada (boton Conectar) ya tenemos la red objetivo.
        directNetwork?.let {
            connectivity.bindProcessToNetwork(it)
            return
        }

        // Modo STA (camara en la red local). Si el movil esta en una Wi-Fi
        // (router), atarse a ella: un router portatil sin Internet no es la
        // ruta por defecto y con datos moviles activos el trafico se iria por
        // la red movil. Si no hay Wi-Fi (la camara esta en el hotspot del
        // propio movil) no hay red que esperar: sin binding.
        if (SonyCamera.cameraHost != null) {
            @Suppress("DEPRECATION")
            val wifiNetwork = connectivity.allNetworks.firstOrNull {
                connectivity.getNetworkCapabilities(it)
                    ?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) == true
            }
            connectivity.bindProcessToNetwork(wifiNetwork)
            return
        }

        // Si no, engancharse a la WiFi activa (conexion manual desde Ajustes).
        networkCallback?.let { runCatching { connectivity.unregisterNetworkCallback(it) } }
        networkCallback = null
        connectivity.bindProcessToNetwork(null)

        val latch = CountDownLatch(1)
        var network: Network? = null
        val callback = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(n: Network) {
                network = n
                latch.countDown()
            }
        }
        networkCallback = callback
        connectivity.requestNetwork(
            NetworkRequest.Builder()
                .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                .build(),
            callback,
        )
        if (!latch.await(10, TimeUnit.SECONDS)) {
            throw IllegalStateException(Strings.t("No WiFi: use the Link button or Settings > WiFi"))
        }
        connectivity.bindProcessToNetwork(network)
    }

    private fun streamAndRender(url: String, generation: Int) {
        val stream = LiveviewStream(url)
        stream.start()
        if (!registerStream(stream, generation)) {
            stream.stop()
            return
        }

        // Dos bitmaps reutilizados en alternancia: mientras la GPU consume
        // uno, el siguiente frame se decodifica en el otro.
        var bitmap: Bitmap? = null
        val reuse = arrayOfNulls<Bitmap>(2)
        var reuseIdx = 0
        val decodeOptions = BitmapFactory.Options().apply { inMutable = true }
        var fps = 0f
        var fpsWindowStart = SystemClock.elapsedRealtime()
        var fpsWindowCount = 0
        var lastFrameAt = SystemClock.elapsedRealtime()
        var exposure: Exposure? = null
        var lastMeterAt = 0L
        val peakingProcessor = FocusPeakingProcessor()
        var peakingOverlay: Bitmap? = null
        var lastPeakingAt = 0L

        try {
            while (isSessionActive(generation)) {
                val frame = stream.awaitFrame(250)
                val now = SystemClock.elapsedRealtime()

                if (frame == null) {
                    val stalled = now - lastFrameAt
                    if (capturing) {
                        // El liveview se pausa mientras la camara captura y
                        // procesa la foto: es normal, no es perdida de senal.
                        // Reset del contador para no forzar reconexion tras
                        // una exposicion larga.
                        lastFrameAt = now
                        drawFrame(bitmap, Strings.t("CAPTURING..."), fps, -1, stream.framesDropped, exposure, peakingOverlay)
                        continue
                    }
                    if (stalled > 20_000) {
                        throw IllegalStateException(Strings.t("no frames for 20s"))
                    }
                    if (stalled > 1200) {
                        drawFrame(bitmap, Strings.tf("NO SIGNAL %d s (%s)", stalled / 1000, stream.status), fps, -1, stream.framesDropped, exposure, peakingOverlay)
                    }
                    continue
                }

                decodeOptions.inBitmap = reuse[reuseIdx]
                val decoded = try {
                    BitmapFactory.decodeByteArray(frame.jpeg, 0, frame.jpeg.size, decodeOptions)
                } catch (_: IllegalArgumentException) {
                    decodeOptions.inBitmap = null
                    BitmapFactory.decodeByteArray(frame.jpeg, 0, frame.jpeg.size, decodeOptions)
                } ?: continue  // JPEG corrupto ocasional
                reuse[reuseIdx] = decoded
                reuseIdx = (reuseIdx + 1) % 2
                bitmap = decoded

                fpsWindowCount++
                lastFrameAt = now
                if (now - fpsWindowStart >= 1000) {
                    fps = fpsWindowCount * 1000f / (now - fpsWindowStart)
                    fpsWindowStart = now
                    fpsWindowCount = 0
                }

                val ageMs = SystemClock.elapsedRealtime() - frame.receivedAtMs
                if (now - lastWifiSampleAt >= 1000) {
                    lastWifiSampleAt = now
                    sampleWifi()
                }
                // El analisis de exposicion es caro: muestrear ~7 veces/s basta
                exposure = when {
                    !meterOn -> null
                    now - lastMeterAt >= 150 -> {
                        lastMeterAt = now
                        computeExposure(bitmap)
                    }
                    else -> exposure
                }
                peakingOverlay = when {
                    peakingColor == PeakingColor.OFF -> null
                    now - lastPeakingAt >= 120 -> {
                        lastPeakingAt = now
                        peakingProcessor.compute(bitmap, peakingColor, peakingSensitivity)
                    }
                    else -> peakingOverlay
                }
                drawFrame(bitmap, null, fps, ageMs, stream.framesDropped, exposure, peakingOverlay)
            }
        } finally {
            stream.stop()
            clearStream(stream)
        }
    }

    /** Lee la salud del WiFi al que esta unida la app (la red de la camara).
     *  RSSI y velocidad de enlace explican caidas de fps por senal debil. */
    @Suppress("DEPRECATION")
    private fun sampleWifi() {
        runCatching {
            val wifi = applicationContext.getSystemService(WifiManager::class.java)
            val info = wifi?.connectionInfo ?: return
            // rssi -127 es el valor "invalido" de Android; lo tratamos como desconocido
            wifiRssi = if (info.rssi > -127) info.rssi else 0
            wifiLinkMbps = if (info.linkSpeed > 0) info.linkSpeed else 0
            val channel = wifiChannelOf(info.frequency)
            wifiChannel = channel
            wifiOverlapping = if (channel > 0) countOverlappingNetworks(wifi, info.frequency, info.bssid) else -1
        }
    }

    /** Canal WiFi a partir de la frecuencia en MHz (2.4 y 5 GHz); -1 si no se sabe. */
    private fun wifiChannelOf(freqMhz: Int): Int = when {
        freqMhz == 2484 -> 14
        freqMhz in 2412..2472 -> (freqMhz - 2407) / 5
        freqMhz in 5170..5895 -> (freqMhz - 5000) / 5
        else -> -1
    }

    /**
     * Redes vecinas que se solapan con el canal de la camara, segun el ultimo
     * escaneo que el sistema tenga en cache (no se lanza ninguno). En 2.4 GHz
     * dos canales interfieren si estan a menos de 5 canales (20 MHz) de
     * distancia. Las mas debiles de -85 dBm apenas molestan y no cuentan.
     * Necesita permiso de ubicacion; sin el devuelve -1 y el HUD no lo muestra.
     */
    private fun countOverlappingNetworks(wifi: WifiManager, freqMhz: Int, ownBssid: String?): Int {
        // Desde Android 10 getScanResults() exige ubicacion precisa
        if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) return -1
        val results = runCatching { wifi.scanResults }.getOrNull() ?: return -1
        if (results.isEmpty()) return -1
        val nowUs = SystemClock.elapsedRealtime() * 1000
        return results.count { r ->
            r.BSSID != null && !r.BSSID.equals(ownBssid, ignoreCase = true) &&
                r.level >= -85 &&
                nowUs - r.timestamp < 120_000_000L &&  // escaneos de los ultimos 2 min
                overlaps(freqMhz, r.frequency)
        }
    }

    private fun overlaps(a: Int, b: Int): Boolean {
        val bothIn24 = a in 2400..2500 && b in 2400..2500
        return if (bothIn24) kotlin.math.abs(a - b) < 25 else a == b
    }

    // -- dibujo -------------------------------------------------------------------

    /** Fills [out] with the preview fit inside the area defined by [topInset]. */
    private fun fitPreviewRect(out: RectF, canvas: Canvas, bitmap: Bitmap, topInset: Int, viewRotation: Int) {
        val freeLeft = safeInsetLeft.toFloat()
        val freeTop = maxOf(safeInsetTop, topInset).toFloat()
        val freeRight = (canvas.width - maxOf(videoRightInset, safeInsetRight)).toFloat()
        val freeBottom = (canvas.height - maxOf(videoBottomInset, safeInsetBottom)).toFloat()
        val freeW = maxOf(1f, freeRight - freeLeft)
        val freeH = maxOf(1f, freeBottom - freeTop)
        val cx = freeLeft + freeW / 2f
        val cy = freeTop + freeH / 2f
        // Con 90/270 grados el encaje se calcula con los ejes intercambiados
        val swap = viewRotation % 180 != 0
        val availW = if (swap) freeH else freeW
        val availH = if (swap) freeW else freeH
        val scale = minOf(availW / bitmap.width, availH / bitmap.height)
        val w = bitmap.width * scale
        val h = bitmap.height * scale
        // Caja ocupada en pantalla (para cuadricula y enfoque tactil)
        if (swap) out.set(cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2)
        else out.set(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    }

    private fun drawFrame(
        bitmap: Bitmap?, alert: String?, fps: Float, ageMs: Long, dropped: Int,
        exposure: Exposure? = null,
        peakingOverlay: Bitmap? = null,
    ) {
        val holder = surface.holder
        if (holder.surface?.isValid != true) return
        // Canvas por hardware: escalar y rotar el bitmap pasa a hacerlo la
        // GPU, que es lo que evita drops con rotacion o frames pesados
        val canvas: Canvas = (if (Build.VERSION.SDK_INT >= 26) holder.lockHardwareCanvas() else holder.lockCanvas())
            ?: return
        try {
            canvas.drawColor(Color.BLACK)
            if (bitmap != null) {
                val shortSide = minOf(bitmap.width, bitmap.height).toFloat()
                val longSide = maxOf(bitmap.width, bitmap.height).toFloat()
                val is169 = kotlin.math.abs(longSide / shortSide - 16f / 9f) < 0.02f
                if (is169 != previewIs169) {
                    previewIs169 = is169
                    surface.post { applyDockBackground() }
                }
                val viewRotation = effectiveRotation()
                // Area libre: la pantalla menos el hueco del panel de control y cutouts/barras
                fitPreviewRect(lastFitRect, canvas, bitmap, videoTopInset, viewRotation)
                // HUD and alerts ignore the sheet inset so they stay put when it opens.
                fitPreviewRect(hudFitRect, canvas, bitmap, hudTopInset, viewRotation)
                val cx = lastFitRect.centerX()
                // Mapear explicitamente las cuatro esquinas evita que el orden
                // interno de scale/rotate cambie el eje del espejo. El reflejo
                // se aplica al final sobre X de pantalla en los cuatro angulos.
                frameSrcCorners[0] = 0f;                  frameSrcCorners[1] = 0f
                frameSrcCorners[2] = bitmap.width.toFloat(); frameSrcCorners[3] = 0f
                frameSrcCorners[4] = bitmap.width.toFloat(); frameSrcCorners[5] = bitmap.height.toFloat()
                frameSrcCorners[6] = 0f;                  frameSrcCorners[7] = bitmap.height.toFloat()
                val l = lastFitRect.left
                val t = lastFitRect.top
                val r = lastFitRect.right
                val b = lastFitRect.bottom
                when (viewRotation) {
                    90 -> frameDstCorners.apply {
                        this[0] = r; this[1] = t; this[2] = r; this[3] = b
                        this[4] = l; this[5] = b; this[6] = l; this[7] = t
                    }
                    180 -> frameDstCorners.apply {
                        this[0] = r; this[1] = b; this[2] = l; this[3] = b
                        this[4] = l; this[5] = t; this[6] = r; this[7] = t
                    }
                    270 -> frameDstCorners.apply {
                        this[0] = l; this[1] = b; this[2] = l; this[3] = t
                        this[4] = r; this[5] = t; this[6] = r; this[7] = b
                    }
                    else -> frameDstCorners.apply {
                        this[0] = l; this[1] = t; this[2] = r; this[3] = t
                        this[4] = r; this[5] = b; this[6] = l; this[7] = b
                    }
                }
                if (mirror) {
                    for (i in frameDstCorners.indices step 2) {
                        frameDstCorners[i] = 2f * cx - frameDstCorners[i]
                    }
                }
                frameMatrix.reset()
                frameMatrix.setPolyToPoly(frameSrcCorners, 0, frameDstCorners, 0, 4)
                canvas.drawBitmap(bitmap, frameMatrix, bitmapPaint)
                peakingOverlay?.let { canvas.drawBitmap(it, frameMatrix, peakingPaint) }
                drawGrid(canvas, lastFitRect)
                drawFocusMarker(canvas)
                if (exposure != null) drawMeter(canvas, exposure)
            } else {
                lastFitRect.set(0f, 0f, 0f, 0f)
                hudFitRect.set(0f, 0f, 0f, 0f)
            }
            val hudBase = hudFitRect
            val hudX = if (hudBase.isEmpty) 24f + safeInsetLeft else hudBase.left + 24f
            // The HUD stays at the preview's top-left corner. Opening the
            // settings sheet must not push it into the middle of the screen.
            var hudY = if (hudBase.isEmpty) {
                maxOf(safeInsetTop, hudTopInset) + 40f
            } else {
                hudBase.top + 40f
            }
            if (hudOn && hudShowDiag) {
                val hud = if (ageMs >= 0) {
                    "%.1f fps | age %d ms | drops %d".format(fps, ageMs, dropped)
                } else {
                    "%.1f fps | drops %d".format(fps, dropped)
                }
                canvas.drawText(hud, hudX, hudY, hudPaint)
                // Segunda linea: salud del WiFi de la camara (si hay lectura)
                if (wifiRssi != 0) {
                    val quality = when {
                        wifiRssi >= -60 -> "good"
                        wifiRssi >= -70 -> "fair"
                        else -> "weak"
                    }
                    val link = if (wifiLinkMbps > 0) " | link %d Mbps".format(wifiLinkMbps) else ""
                    val ch = when {
                        wifiChannel <= 0 -> ""
                        wifiOverlapping < 0 -> " | ch %d".format(wifiChannel)
                        else -> " | ch %d (%d nearby)".format(wifiChannel, wifiOverlapping)
                    }
                    val wifiLine = "wifi %d dBm (%s)%s%s".format(wifiRssi, quality, ch, link)
                    wifiPaint.color = when {
                        wifiRssi >= -60 -> Color.rgb(0, 255, 128)   // verde
                        wifiRssi >= -70 -> Color.rgb(255, 200, 0)   // ambar
                        else -> Color.rgb(255, 80, 80)              // rojo
                    }
                    canvas.drawText(wifiLine, hudX, hudY + 40f, wifiPaint)
                    hudY += 40f  // el alert/zoom bajan para no solaparse
                }
            }
            if (alert != null) {
                val lower = alert.lowercase()
                if (lower.contains("hdmi") || lower.contains("uvc") || lower.contains("capture")) {
                    drawWaitingStatus(canvas, alert, lastFitRect.takeIf { !it.isEmpty }, true)
                } else {
                    canvas.drawText(alert, hudX, hudY + 56f, alertPaint)
                }
            }
            zoomText?.let {
                if (SystemClock.elapsedRealtime() < zoomTextUntil) {
                    canvas.drawText(it, hudX, hudY + 100f, hudPaint)
                } else {
                    zoomText = null
                }
            }
            // Linea de exposicion (ISO/obturador/EV/F) centrada sobre el zoom W/T.
            if (hudOn) {
                val expoItems = listOfNotNull(
                    if (hudShowIso) hudIso?.let { "ISO $it" } else null,
                    if (hudShowShutter) hudShutter else null,
                    if (hudShowEv) hudEv?.let { "EV $it" } else null,
                    if (hudShowF) hudF?.let { "F$it" } else null,
                )
                val density = resources.displayMetrics.density
                val dockIns = if (dockHeight > 0) dockHeight else (148 * density).toInt()
                val zoomH = if (::zoomBar.isInitialized && zoomBar.height > 0) {
                    zoomBar.height
                } else {
                    (30 * density).toInt()
                }
                if (hudExpoBig && expoItems.isNotEmpty()) {
                    drawBigExposure(canvas, expoItems, dockIns, zoomH, density)
                } else {
                    val expoLine = expoItems.joinToString("   ")
                    if (expoLine.isNotEmpty()) {
                        val y = canvas.height - dockIns - (8 * density).toInt() - zoomH - (14 * density).toInt()
                        val w = expoPaint.measureText(expoLine)
                        canvas.drawText(expoLine, canvas.width / 2f - w / 2f, y.toFloat(), expoPaint)
                    }
                }
            }
        } finally {
            holder.unlockCanvasAndPost(canvas)
        }
    }

    /**
     * Selfie-friendly exposure strip: white bold values with a thin dark
     * outline (no solid boxes), each separated by a gap, centered just above
     * the W/T bar. Scales down to fit narrow screens while staying legible.
     */
    private fun drawBigExposure(
        canvas: Canvas,
        items: List<String>,
        dockIns: Int,
        zoomH: Int,
        density: Float,
    ) {
        val gap = 20f * density
        val baseTs = 22f * density
        val maxW = canvas.width - 24f * density

        fun measure(ts: Float): Pair<List<Float>, Float> {
            expoBigPaint.textSize = ts
            val ws = items.map { expoBigPaint.measureText(it) }
            return ws to (ws.sum() + gap * (items.size - 1))
        }
        var (widths, total) = measure(baseTs)
        if (total > maxW && total > 0f) {
            val k = maxW / total
            val ts = (baseTs * k).coerceAtLeast(11f * density)
            val (w2, t2) = measure(ts)
            widths = w2; total = t2
        }
        expoStrokePaint.textSize = expoBigPaint.textSize
        expoStrokePaint.strokeWidth = 2f * density
        // Lift the row above the W/T bar: the bar's own bottom margin is
        // dockInset + 8dp, so clear it by ~14dp to keep the spacing even.
        val baseline = canvas.height - dockIns - zoomH - (22f * density)
        var x = (canvas.width - total) / 2f
        items.forEachIndexed { i, text ->
            val cx = x + widths[i] / 2f
            canvas.drawText(text, cx, baseline, expoStrokePaint)
            canvas.drawText(text, cx, baseline, expoBigPaint)
            x += widths[i] + gap
        }
    }

    private fun drawGrid(canvas: Canvas, r: RectF) {
        when (grid) {
            Grid.OFF -> Unit
            Grid.TERCIOS, Grid.TERCIOS_DIAG -> {
                for (i in 1..2) {
                    val x = r.left + r.width() * i / 3f
                    val y = r.top + r.height() * i / 3f
                    canvas.drawLine(x, r.top, x, r.bottom, gridPaint)
                    canvas.drawLine(r.left, y, r.right, y, gridPaint)
                }
                if (grid == Grid.TERCIOS_DIAG) {
                    canvas.drawLine(r.left, r.top, r.right, r.bottom, gridPaint)
                    canvas.drawLine(r.left, r.bottom, r.right, r.top, gridPaint)
                }
            }
            Grid.CRUZ -> {
                val cx = r.centerX()
                val cy = r.centerY()
                canvas.drawLine(cx, r.top, cx, r.bottom, gridPaint)
                canvas.drawLine(r.left, cy, r.right, cy, gridPaint)
                canvas.drawCircle(cx, cy, minOf(r.width(), r.height()) * 0.04f, gridPaint)
            }
        }
    }

    private fun gridLabel() = when (grid) {
        Grid.OFF -> "off"
        Grid.TERCIOS -> "3x3"
        Grid.TERCIOS_DIAG -> "3x3+X"
        Grid.CRUZ -> "cross"
    }

    private fun cycleGrid() {
        grid = Grid.entries[(grid.ordinal + 1) % Grid.entries.size]
        getPreferences(MODE_PRIVATE).edit().putInt("grid", grid.ordinal).apply()
        btnGrid.text = Strings.tf("Grid %s", Strings.t(gridLabel()))
        highlightValue(btnGrid, grid != Grid.OFF)
    }

    private fun drawFocusMarker(canvas: Canvas) {
        val marker = focusMarker ?: return
        if (SystemClock.elapsedRealtime() > focusMarkerUntil) {
            focusMarker = null
            return
        }
        canvas.drawRect(
            marker.first - 40, marker.second - 40,
            marker.first + 40, marker.second + 40,
            focusPaint,
        )
    }

    // -- medidor de exposicion (calculado del liveview; la API de Sony no
    //    expone el fotometro interno de la camara) --------------------------------

    private class Exposure(val hist: IntArray, val evOffset: Float, val clipShadows: Float, val clipHighlights: Float)

    private val linearLut = FloatArray(256) { Math.pow(it / 255.0, 2.2).toFloat() }
    private var sampleRow = IntArray(0)

    private fun computeExposure(bitmap: Bitmap): Exposure {
        val w = bitmap.width
        val h = bitmap.height
        if (sampleRow.size != w) sampleRow = IntArray(w)
        val hist = IntArray(64)
        var sumLinear = 0f
        var n = 0
        var shadows = 0
        var highlights = 0
        val stepY = maxOf(1, h / 60)
        val stepX = maxOf(1, w / 120)
        var y = 0
        while (y < h) {
            bitmap.getPixels(sampleRow, 0, w, 0, y, w, 1)
            var x = 0
            while (x < w) {
                val c = sampleRow[x]
                // Luma BT.709 en aritmetica entera
                val luma = ((c shr 16 and 0xFF) * 54 + (c shr 8 and 0xFF) * 183 + (c and 0xFF) * 19) shr 8
                hist[luma shr 2]++
                sumLinear += linearLut[luma]
                if (luma <= 4) shadows++ else if (luma >= 251) highlights++
                n++
                x += stepX
            }
            y += stepY
        }
        val meanLinear = sumLinear / n
        // Desviacion respecto al gris medio (18% reflectancia)
        val ev = (Math.log((meanLinear / 0.18f).toDouble()) / Math.log(2.0)).toFloat()
        return Exposure(hist, ev, shadows * 100f / n, highlights * 100f / n)
    }

    private val meterBgPaint = Paint().apply { color = Color.argb(130, 0, 0, 0) }
    private val meterBarPaint = Paint().apply { color = Color.argb(220, 255, 255, 255) }
    private val meterTextPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE; textSize = 28f
    }
    private val meterClipPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.rgb(255, 80, 80); textSize = 28f
    }

    private fun drawMeter(canvas: Canvas, exposure: Exposure) {
        val w = 340f
        val h = 130f
        val left = 24f + safeInsetLeft
        // Siempre dentro del area de video, por encima del panel y barra inferior
        val bottom = canvas.height - maxOf(videoBottomInset, safeInsetBottom) - 16f
        val top = bottom - h
        canvas.drawRect(left, top, left + w, bottom, meterBgPaint)

        val histTop = top + 10f
        val histBottom = bottom - 42f
        val histHeight = histBottom - histTop
        val maxCount = exposure.hist.max().coerceAtLeast(1)
        val barW = (w - 20f) / exposure.hist.size
        exposure.hist.forEachIndexed { i, count ->
            val x = left + 10f + i * barW
            val barH = histHeight * count / maxCount
            canvas.drawRect(x, histBottom - barH, x + barW - 1f, histBottom, meterBarPaint)
        }

        val evText = String.format("%+.1f EV", exposure.evOffset)
        canvas.drawText(evText, left + 10f, bottom - 12f, meterTextPaint)
        val clipText = String.format(
            "low %.0f%%  high %.0f%%",
            exposure.clipShadows, exposure.clipHighlights,
        )
        val clipPaint = if (exposure.clipShadows > 20 || exposure.clipHighlights > 5) meterClipPaint else meterTextPaint
        canvas.drawText(clipText, left + 130f, bottom - 12f, clipPaint)
    }

    private fun drawMessage(message: String, hourglass: Boolean = false) {
        val holder = surface.holder
        if (holder.surface?.isValid != true) return
        // Mismo tipo de canvas que drawFrame: mezclar software y hardware
        // sobre la misma surface da problemas en algunos dispositivos
        val canvas = (if (Build.VERSION.SDK_INT >= 26) holder.lockHardwareCanvas() else holder.lockCanvas())
            ?: return
        try {
            canvas.drawColor(Color.BLACK)
            // Same anchor as the UVC status: the preview rect when a frame has
            // been fitted, the whole surface otherwise. Centering it inside the
            // inset area put the WiFi message visibly higher than the preview.
            drawWaitingStatus(canvas, message, lastFitRect.takeIf { !it.isEmpty }, hourglass)
        } finally {
            holder.unlockCanvasAndPost(canvas)
        }
    }

    private fun drawWaitingStatus(
        canvas: Canvas,
        message: String,
        area: RectF? = null,
        hourglass: Boolean = false,
    ) {
        val centerX = area?.centerX() ?: (canvas.width / 2f)
        val centerY = area?.centerY() ?: (canvas.height / 2f)
        if (hourglass) {
            FontAwesomeIcons.draw(
                canvas, this, FontAwesomeIcons.HOURGLASS,
                centerX, centerY - 58f, 52f, Color.WHITE, alpha = 150,
            )
        }
        val paint = Paint(alertPaint).apply {
            color = Color.argb(170, 255, 255, 255)
            textSize = 30f
            textAlign = Paint.Align.CENTER
        }
        val lines = message.split("\n")
        val lineHeight = 38f
        val startY = centerY + 14f - ((lines.size - 1) * lineHeight) / 2f
        lines.forEachIndexed { i, line ->
            canvas.drawText(line, centerX, startY + i * lineHeight, paint)
        }
    }

}
