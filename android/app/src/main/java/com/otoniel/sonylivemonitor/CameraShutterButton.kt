package com.otoniel.sonylivemonitor

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.view.View
import kotlin.math.min

/** Camera-style shutter: white ring in photo mode, red disc in movie mode. */
class CameraShutterButton(context: Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val ring = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 3.5f * density
        color = Color.argb(235, 255, 255, 255)
    }
    private val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.FILL
        color = Color.argb(205, 10, 12, 16)
    }
    private val disc = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }

    private var movieMode = false
    private var recording = false

    init {
        isClickable = true
        isFocusable = true
        contentDescription = "Shutter"
    }

    fun update(shootMode: String, recording: Boolean) {
        val movie = shootMode == "movie"
        if (movie == movieMode && recording == this.recording) return
        movieMode = movie
        this.recording = recording
        contentDescription = when {
            recording -> "Stop recording"
            movie -> "Start recording"
            else -> "Take photo"
        }
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx = width / 2f
        val cy = height / 2f
        val radius = min(width, height) / 2f - 2f * density

        canvas.drawCircle(cx, cy, radius, body)
        canvas.drawCircle(cx, cy, radius - ring.strokeWidth / 2f, ring)

        disc.color = if (movieMode) Color.rgb(255, 76, 86) else Color.rgb(246, 247, 249)
        canvas.drawCircle(cx, cy, radius * 0.64f, disc)

        val glyph = when {
            recording -> FontAwesomeIcons.PAUSE
            movieMode -> FontAwesomeIcons.VIDEO
            else -> FontAwesomeIcons.CAMERA
        }
        FontAwesomeIcons.draw(
            canvas, context, glyph, cx, cy, radius * 0.78f,
            if (movieMode) Color.WHITE else Color.rgb(12, 14, 18),
        )
    }

    override fun performClick(): Boolean {
        super.performClick()
        return true
    }
}
