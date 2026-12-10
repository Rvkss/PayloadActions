package com.rvkss.miuioneui

import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.Drawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.GridLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.text.Editable
import android.text.TextWatcher
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    data class AppEntry(
        val label: String,
        val packageName: String,
        val icon: Drawable
    )

    private lateinit var appsGrid: GridLayout
    private lateinit var searchBox: EditText
    private var allApps = listOf<AppEntry>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(24), dp(18), dp(12))
            setBackgroundColor(Color.rgb(245, 246, 250))
        }

        val heading = TextView(this).apply {
            text = "My Launcher"
            textSize = 28f
            setTextColor(Color.rgb(30, 30, 40))
            gravity = Gravity.CENTER_VERTICAL
        }

        val subtitle = TextView(this).apply {
            text = "Your apps, your style"
            textSize = 14f
            setTextColor(Color.GRAY)
        }

        searchBox = EditText(this).apply {
            hint = "Search apps..."
            textSize = 16f
            singleLine = true
            setPadding(dp(16), dp(10), dp(16), dp(10))
            setBackgroundColor(Color.WHITE)
        }

        val scrollView = ScrollView(this)

        appsGrid = GridLayout(this).apply {
            columnCount = 4
            useDefaultMargins = false
        }

        scrollView.addView(
            appsGrid,
            ScrollView.LayoutParams(
                ScrollView.LayoutParams.MATCH_PARENT,
                ScrollView.LayoutParams.WRAP_CONTENT
            )
        )

        root.addView(heading)
        root.addView(subtitle)

        root.addView(
            searchBox,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                dp(54)
            ).apply {
                topMargin = dp(20)
                bottomMargin = dp(18)
            }
        )

        root.addView(
            scrollView,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                0,
                1f
            )
        )

        setContentView(root)

        loadApps()

        searchBox.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(
                s: CharSequence?, start: Int, count: Int, after: Int
            ) {}

            override fun onTextChanged(
                s: CharSequence?, start: Int, before: Int, count: Int
            ) {
                showApps(s?.toString().orEmpty())
            }

            override fun afterTextChanged(s: Editable?) {}
        })
    }

    private fun loadApps() {
        val intent = Intent(Intent.ACTION_MAIN).apply {
            addCategory(Intent.CATEGORY_LAUNCHER)
        }

        allApps = packageManager.queryIntentActivities(intent, 0)
            .mapNotNull { info ->
                try {
                    AppEntry(
                        label = info.loadLabel(packageManager).toString(),
                        packageName = info.activityInfo.packageName,
                        icon = info.loadIcon(packageManager)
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

        val filteredApps = allApps.filter {
            it.label.contains(query, ignoreCase = true)
        }

        filteredApps.forEach { app ->
            val tile = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(4), dp(12), dp(4), dp(12))
                isClickable = true
                isFocusable = true
                contentDescription = app.label

                setOnClickListener {
                    val launchIntent =
                        packageManager.getLaunchIntentForPackage(app.packageName)

                    if (launchIntent != null) {
                        startActivity(launchIntent)
                    }
                }
            }

            val icon = ImageView(this).apply {
                setImageDrawable(app.icon)
                scaleType = ImageView.ScaleType.FIT_CENTER
            }

            tile.addView(
                icon,
                LinearLayout.LayoutParams(dp(52), dp(52))
            )

            val name = TextView(this).apply {
                text = app.label
                textSize = 11f
                maxLines = 2
                gravity = Gravity.CENTER
                setTextColor(Color.rgb(35, 35, 45))
            }

            tile.addView(
                name,
                LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply {
                    topMargin = dp(6)
                }
            )

            val params = GridLayout.LayoutParams().apply {
                width = 0
                height = GridLayout.LayoutParams.WRAP_CONTENT
                columnSpec = GridLayout.spec(
                    GridLayout.UNDEFINED, 1f
                )
                setMargins(dp(3), dp(3), dp(3), dp(3))
            }

            appsGrid.addView(tile, params)
        }
    }

    private fun dp(value: Int): Int {
        return (value * resources.displayMetrics.density).toInt()
    }
}
