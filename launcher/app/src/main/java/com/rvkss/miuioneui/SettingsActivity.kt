package com.rvkss.miuioneui

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.*

class SettingsActivity : Activity() {
    private val ink = Color.rgb(30, 38, 55)
    private val muted = Color.rgb(112, 124, 146)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dark = LauncherPrefs.darkMode(this)
        val bg = if (dark) Color.rgb(13, 17, 25) else Color.rgb(242, 245, 251)
        val surface = if (dark) Color.rgb(29, 36, 49) else Color.WHITE
        val fg = if (dark) Color.WHITE else ink
        window.statusBarColor = bg
        window.navigationBarColor = bg
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = if (dark) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(22), dp(20), dp(28))
            setBackgroundColor(bg)
        }
        root.addView(TextView(this).apply {
            text = "Personalization"
            textSize = 28f
            setTextColor(fg)
            setTypeface(null, Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "Make your home screen feel like yours"
            textSize = 14f
            setTextColor(muted)
            setPadding(0, dp(5), 0, dp(20))
        })

        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply {
                setColor(surface)
                cornerRadius = dp(24).toFloat()
            }
            setPadding(dp(16), dp(10), dp(16), dp(10))
            elevation = dp(2).toFloat()
        }
        addChoice(panel, "App grid columns", listOf("3", "4", "5", "6"),
            LauncherPrefs.columns(this).toString(), fg) {
            LauncherPrefs.setColumns(this, it.toInt())
            saved()
        }
        addChoice(panel, "App icon size", listOf("40", "48", "50", "56", "64", "72"),
            LauncherPrefs.iconSize(this).toString(), fg) {
            LauncherPrefs.setIconSize(this, it.toInt())
            saved()
        }
        addChoice(panel, "App sorting", listOf("name", "package"),
            LauncherPrefs.sortOrder(this), fg) {
            LauncherPrefs.setSortOrder(this, it)
            saved()
        }
        panel.addView(makeSwitch("Show app names", LauncherPrefs.showLabels(this), fg) {
            LauncherPrefs.setShowLabels(this, it)
        })
        panel.addView(makeSwitch("Dark appearance", dark, fg) {
            LauncherPrefs.setDarkMode(this, it)
            recreate()
        })
        root.addView(panel)

        root.addView(TextView(this).apply {
            text = "DESIGN"
            textSize = 10f
            letterSpacing = .16f
            setTypeface(null, Typeface.BOLD)
            setTextColor(muted)
            setPadding(dp(4), dp(24), 0, dp(8))
        })
        root.addView(TextView(this).apply {
            text = "Soft surfaces • rounded folders • subtle motion\n\nThese options customize the launcher only. Android system panels and MIUI SystemUI remain unchanged."
            textSize = 13f
            setTextColor(muted)
            setPadding(dp(4), 0, dp(4), 0)
        })
        setContentView(ScrollView(this).apply { addView(root) })
    }

    private fun makeSwitch(label: String, checked: Boolean, color: Int, changed: (Boolean) -> Unit) =
        Switch(this).apply {
            text = label
            textSize = 15f
            setTextColor(color)
            isChecked = checked
            setPadding(0, dp(10), 0, dp(10))
            setOnCheckedChangeListener { _, value -> changed(value) }
        }

    private fun addChoice(
        parent: LinearLayout,
        title: String,
        values: List<String>,
        selected: String,
        color: Int,
        onSelect: (String) -> Unit
    ) {
        parent.addView(TextView(this).apply {
            text = title
            textSize = 15f
            setTypeface(null, Typeface.BOLD)
            setTextColor(color)
            setPadding(0, dp(12), 0, dp(5))
        })
        val spinner = Spinner(this)
        spinner.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, values)
        var initial = true
        spinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: AdapterView<*>?) = Unit
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) {
                if (initial) initial = false else onSelect(values[position])
            }
        }
        spinner.setSelection(values.indexOf(selected).coerceAtLeast(0))
        parent.addView(spinner)
    }

    private fun saved() {
        Toast.makeText(this, "Setting saved. Home screen par wapas jaayein.", Toast.LENGTH_SHORT).show()
    }

    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()
}
