package com.otoniel.sonylivemonitor

import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.graphics.drawable.Drawable

// Font Awesome Free 6 glyphs (CC BY 4.0); license in assets/fonts.
object FontAwesomeIcons {
    const val CAMERA = "\uf030"
    const val VIDEO = "\uf03d"
    const val IMAGES = "\uf302"
    const val IMAGE = "\uf03e"
    const val GEAR = "\uf013"
    const val VOLUME = "\uf028"
    const val WIFI = "\uf1eb"
    const val PLAY = "\uf04b"
    const val PAUSE = "\uf04c"
    const val SLIDERS = "\uf1de"
    const val CHEVRON_LEFT = "\uf053"
    const val CHEVRON_RIGHT = "\uf054"
    const val EXPAND = "\uf065"
    const val ARROWS_ROTATE = "\uf021"
    const val SUN = "\uf185"
    const val STOPWATCH = "\uf2f2"
    const val ADJUST = "\uf042"
    const val BOLT = "\uf0e7"
    const val HOURGLASS = "\uf254"
    const val FAN = "\uf863"
    const val GAUGE = "\uf624"
    const val LOCATION = "\uf3c5"

    @Volatile
    private var cached: Typeface? = null

    fun typeface(context: Context): Typeface =
        cached ?: synchronized(this) {
            cached ?: Typeface.createFromAsset(
                context.applicationContext.assets,
                "fonts/fa-solid-900.ttf"
            ).also { cached = it }
        }

    fun draw(
        canvas: Canvas,
        context: Context,
        glyph: String,
        cx: Float,
        cy: Float,
        size: Float,
        color: Int,
        alpha: Int = 255,
    ) {
        val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            typeface = this@FontAwesomeIcons.typeface(context)
            textSize = size
            this.color = color
            this.alpha = alpha
            textAlign = Paint.Align.CENTER
        }
        val baseline = cy - (paint.descent() + paint.ascent()) / 2f
        canvas.drawText(glyph, cx, baseline, paint)
    }

    fun drawable(context: Context, glyph: String, sizeDp: Float, color: Int): Drawable =
        GlyphDrawable(
            context.applicationContext,
            glyph,
            sizeDp * context.resources.displayMetrics.density,
            color,
        )

    private class GlyphDrawable(
        context: Context,
        private val glyph: String,
        private val sizePx: Float,
        private val baseColor: Int,
    ) : Drawable() {
        private val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            typeface = FontAwesomeIcons.typeface(context)
            textSize = sizePx
            color = baseColor
            textAlign = Paint.Align.CENTER
        }
        private var tint: ColorStateList? = null

        override fun draw(canvas: Canvas) {
            val color = tint?.getColorForState(state, baseColor) ?: baseColor
            paint.color = color
            val baseline = bounds.exactCenterY() - (paint.descent() + paint.ascent()) / 2f
            canvas.drawText(glyph, bounds.exactCenterX(), baseline, paint)
        }

        override fun getIntrinsicWidth(): Int = sizePx.toInt()
        override fun getIntrinsicHeight(): Int = sizePx.toInt()

        override fun setAlpha(alpha: Int) {
            paint.alpha = alpha
            invalidateSelf()
        }

        override fun setColorFilter(colorFilter: ColorFilter?) {
            paint.colorFilter = colorFilter
            invalidateSelf()
        }

        @Suppress("DEPRECATION", "OVERRIDE_DEPRECATION")
        override fun getOpacity(): Int = PixelFormat.TRANSLUCENT

        override fun setTintList(tint: ColorStateList?) {
            this.tint = tint
            invalidateSelf()
        }

        override fun isStateful(): Boolean = true

        override fun onStateChange(state: IntArray): Boolean {
            invalidateSelf()
            return true
        }
    }
}
