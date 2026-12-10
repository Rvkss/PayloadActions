
package com.rvkss.miuioneui

import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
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

    private val bgColor = Color.rgb(244, 246, 251)
    private val textColor = Color.rgb(30, 35, 48)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        window.statusBarColor = bgColor
        window.navigationBarColor = bgColor
        window.decorView.systemUiVisibility =
            android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or
            android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(18), dp(18), dp(8))
            setBackgroundColor(bgColor)
        }

        val greeting = TextView(this).apply {
            text = "Good day"
            textSize = 16f
            setTextColor(Color.GRAY)
        }

        val title = TextView(this).apply {
            text = "My Home"
            textSize = 27f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setTextColor(textColor)
        }

        val clockCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            background = rounded(Color.WHITE, 26)
            setPadding(dp(16), dp(18), dp(16), dp(18))
        }

        val clock = TextClock(this).apply {
            format12Hour = "h:mm"
            format24Hour = "HH:mm"
            textSize = 58f
            setTextColor(textColor)
            gravity = Gravity.CENTER
            setTypeface(null, android.graphics.Typeface.BOLD)
        }

        val date = TextClock(this).apply {
            format12Hour = "EEEE, d MMMM"
            format24Hour = "EEEE, d MMMM"
            textSize = 15f
            setTextColor(Color.DKGRAY)
            gravity = Gravity.CENTER
        }

        clockCard.addView(clock)
        clockCard.addView(date)

        searchBox = EditText(this).apply {
            hint = "Search your apps..."
            textSize = 15f
            singleLine = true
            setTextColor(textColor)
            setHintTextColor(Color.GRAY)
            setPadding(dp(16), 0, dp(16), 0)
            background = rounded(Color.WHITE, 18)
        }

        val section = TextView(this).apply {
            text = "Your Apps"
            textSize = 20f
            setTypeface(null, android.graphics.Typeface.BOLD)
            setTextColor(textColor)
        }

        countText = TextView(this).apply {
            textSize = 12f
            setTextColor(Color.GRAY)
        }

        val sectionRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            addView(
                section,
                LinearLayout.LayoutParams(0, dp(42), 1f)
            )
            addView(countText)
        }

        val scroll = ScrollView(this)

        appsGrid = GridLayout(this).apply {
            columnCount = 4
            useDefaultMargins = false
        }

        scroll.addView(appsGrid)

        root.addView(greeting)
        root.addView(title)

        root.addView(
            clockCard,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(145)
            ).apply {
                topMargin = dp(18)
                bottomMargin = dp(18)
            }
        )

        root.addView(
            searchBox,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(52)
            ).apply {
                bottomMargin = dp(12)
            }
        )

        root.addView(sectionRow)

        root.addView(
            scroll,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                0,
                1f
            )
        )

        setContentView(root)

        loadApps()

        searchBox.addTextChangedListener(
            object : android.text.TextWatcher {
                override fun beforeTextChanged(
                    s: CharSequence?, start: Int,
                    count: Int, after: Int
                ) {}

                override fun onTextChanged(
                    s: CharSequence?, start: Int,
                    before: Int, count: Int
                ) {
                    showApps(s?.toString().orEmpty())
                }

                override fun afterTextChanged(
                    s: android.text.Editable?
                ) {}
            }
        )
    }

    private fun loadApps() {
        val intent = Intent(Intent.ACTION_MAIN).apply {
            addCategory(Intent.CATEGORY_LAUNCHER)
        }

        allApps = packageManager.queryIntentActivities(intent, 0)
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
                    GridLayout.UNDEFINED, 1f
                )
                setMargins(dp(2), dp(2), dp(2), dp(2))
            }

            appsGrid.addView(tile, params)
        }
    }

    private fun rounded(color: Int, radius: Int): GradientDrawable {
        return GradientDrawable().apply {
            setColor(color)
            cornerRadius = dp(radius).toFloat()
        }
    }

    private fun dp(value: Int): Int {
        return (value * resources.displayMetrics.density).toInt()
    }
}
