
package com.rvkss.miuioneui

import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.GridLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextClock
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    data class AppEntry(
        val label: String,
        val packageName: String,
        val icon: Drawable
    )

    private lateinit var appsGrid: GridLayout
    private lateinit var searchBox: EditText
    private lateinit var countText: TextView

    private var allApps = listOf<AppEntry>()

    private val bgColor = Color.rgb(244, 246, 250)
    private val textColor = Color.rgb(29, 34, 46)
    private val mutedColor = Color.rgb(112, 119, 133)
    private val accentColor = Color.rgb(70, 91, 160)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        window.statusBarColor = bgColor
        window.navigationBarColor = bgColor

        window.decorView.systemUiVisibility =
            View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or
            View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR

        buildHomeScreen()
        loadApps()
    }

    private fun buildHomeScreen() {

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(bgColor)
            setPadding(dp(18), dp(14), dp(18), dp(8))
        }

        val scroll = ScrollView(this).apply {
            isFillViewport = true
            clipToPadding = false
        }

        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
        }

        // Header

        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }

        val headerText = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(
                0,
                LinearLayout.LayoutParams.WRAP_CONTENT,
                1f
            )
        }

        val greeting = TextView(this).apply {
            text = "WELCOME HOME"
            textSize = 11f
            letterSpacing = 0.12f
            setTextColor(mutedColor)
        }

        val title = TextView(this).apply {
            text = "My Home"
            textSize = 29f
            setTypeface(null, Typeface.BOLD)
            setTextColor(textColor)
        }

        headerText.addView(greeting)
        headerText.addView(title)

        val profile = TextView(this).apply {
            text = "R"
            textSize = 21f
            gravity = Gravity.CENTER
            setTypeface(null, Typeface.BOLD)
            setTextColor(Color.WHITE)
            background = rounded(accentColor, 50)
        }

        header.addView(headerText)
        header.addView(
            profile,
            LinearLayout.LayoutParams(dp(46), dp(46))
        )

        content.addView(header)

        // Clock Card

        val clockCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            background = rounded(Color.WHITE, 26)
            setPadding(dp(16), dp(18), dp(16), dp(18))
            elevation = dp(2).toFloat()
        }

        val clock = TextClock(this).apply {
            format12Hour = "h:mm"
            format24Hour = "HH:mm"
            textSize = 58f
            gravity = Gravity.CENTER
            setTypeface(null, Typeface.BOLD)
            setTextColor(textColor)
        }

        val date = TextClock(this).apply {
            format12Hour = "EEEE, d MMMM"
            format24Hour = "EEEE, d MMMM"
            textSize = 15f
            gravity = Gravity.CENTER
            setTextColor(mutedColor)
        }

        val clockCaption = TextView(this).apply {
            text = "HAVE A GREAT DAY"
            textSize = 10f
            letterSpacing = 0.15f
            setTextColor(accentColor)
            gravity = Gravity.CENTER
        }

        clockCard.addView(clock)
        clockCard.addView(date)

        clockCard.addView(
            clockCaption,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply {
                topMargin = dp(12)
            }
        )

        content.addView(
            clockCard,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(176)
            ).apply {
                topMargin = dp(20)
                bottomMargin = dp(20)
            }
        )

        // Search

        searchBox = EditText(this).apply {
            hint = "Search apps..."
            textSize = 15f
            maxLines = 1
            setSingleLine(true)
            setTextColor(textColor)
            setHintTextColor(mutedColor)
            setPadding(dp(18), 0, dp(18), 0)
            background = rounded(Color.WHITE, 18)
            elevation = dp(1).toFloat()
            inputType = android.text.InputType.TYPE_CLASS_TEXT
        }

        content.addView(
            searchBox,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(54)
            ).apply {
                bottomMargin = dp(20)
            }
        )

        // Apps heading

        val sectionRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }

        val sectionTitle = TextView(this).apply {
            text = "Your Apps"
            textSize = 21f
            setTypeface(null, Typeface.BOLD)
            setTextColor(textColor)
        }

        countText = TextView(this).apply {
            textSize = 12f
            setTextColor(mutedColor)
        }

        sectionRow.addView(
            sectionTitle,
            LinearLayout.LayoutParams(
                0,
                dp(42),
                1f
            )
        )

        sectionRow.addView(countText)
        content.addView(sectionRow)

        // App Grid

        appsGrid = GridLayout(this).apply {
            columnCount = 4
            useDefaultMargins = false
            alignmentMode = GridLayout.ALIGN_BOUNDS
        }

        content.addView(
            appsGrid,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
        )

        val footer = TextView(this).apply {
            text = "MIUI ONE UI LAUNCHER"
            textSize = 10f
            letterSpacing = 0.16f
            gravity = Gravity.CENTER
            setTextColor(mutedColor)
            setPadding(0, dp(22), 0, dp(16))
        }

        content.addView(footer)

        scroll.addView(content)

        root.addView(
            scroll,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                0,
                1f
            )
        )

        setContentView(root)

        // Search listener

        searchBox.addTextChangedListener(
            object : TextWatcher {

                override fun beforeTextChanged(
                    s: CharSequence?,
                    start: Int,
                    count: Int,
                    after: Int
                ) {}

                override fun onTextChanged(
                    s: CharSequence?,
                    start: Int,
                    before: Int,
                    count: Int
                ) {
                    showApps(s?.toString().orEmpty())
                }

                override fun afterTextChanged(
                    s: Editable?
                ) {}
            }
        )
    }

    private fun loadApps() {

        val intent = Intent(Intent.ACTION_MAIN).apply {
            addCategory(Intent.CATEGORY_LAUNCHER)
        }

        allApps = packageManager
            .queryIntentActivities(intent, 0)
            .mapNotNull { info ->

                try {
                    AppEntry(
                        info.loadLabel(packageManager).toString(),
                        info.activityInfo.packageName,
                        info.loadIcon(packageManager)
                    )
                } catch (e: Exception) {
                    null
                }
            }
            .distinctBy { it.packageName }
            .sortedBy { it.label.lowercase() }

        showApps("")
    }

    private fun showApps(query: String) {

        appsGrid.removeAllViews()

        val filtered = allApps.filter {
            it.label.contains(query, ignoreCase = true)
        }

        countText.text = "${filtered.size} apps"

        if (filtered.isEmpty()) {

            val emptyText = TextView(this).apply {
                text = "No apps found"
                textSize = 15f
                gravity = Gravity.CENTER
                setTextColor(mutedColor)
                setPadding(0, dp(35), 0, dp(35))
            }

            val emptyParams = GridLayout.LayoutParams().apply {
                width = GridLayout.LayoutParams.MATCH_PARENT
                height = GridLayout.LayoutParams.WRAP_CONTENT
                columnSpec = GridLayout.spec(0, 4)
            }

            appsGrid.addView(emptyText, emptyParams)
            return
        }

        filtered.forEach { app ->

            val tile = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(3), dp(12), dp(3), dp(12))
                isClickable = true
                isFocusable = true
                contentDescription = app.label

                setOnClickListener {
                    packageManager
                        .getLaunchIntentForPackage(app.packageName)
                        ?.let { startActivity(it) }
                }

                setOnLongClickListener {
                    try {
                        val details = Intent(
                            android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS
                        ).apply {
                            data = android.net.Uri.parse(
                                "package:${app.packageName}"
                            )
                        }
                        startActivity(details)
                    } catch (_: Exception) {
                    }
                    true
                }
            }

            val icon = ImageView(this).apply {
                setImageDrawable(app.icon)
                scaleType = ImageView.ScaleType.FIT_CENTER
            }

            tile.addView(
                icon,
                LinearLayout.LayoutParams(dp(50), dp(50))
            )

            val name = TextView(this).apply {
                text = app.label
                textSize = 11f
                maxLines = 2
                gravity = Gravity.CENTER
                setTextColor(textColor)
                ellipsize = android.text.TextUtils.TruncateAt.END
            }

            tile.addView(
                name,
                LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply {
                    topMargin = dp(7)
                }
            )

            val params = GridLayout.LayoutParams().apply {
                width = 0
                height = GridLayout.LayoutParams.WRAP_CONTENT
                columnSpec = GridLayout.spec(
                    GridLayout.UNDEFINED,
                    1f
                )
                setMargins(dp(2), dp(2), dp(2), dp(2))
            }

            appsGrid.addView(tile, params)
        }
    }

    private fun rounded(
        color: Int,
        radius: Int
    ): GradientDrawable {

        return GradientDrawable().apply {
            setColor(color)
            cornerRadius = dp(radius).toFloat()
        }
    }

    private fun dp(value: Int): Int {
        return (
            value * resources.displayMetrics.density
        ).toInt()
    }
}
