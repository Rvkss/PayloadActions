package com.rvkss.miuioneui

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.widget.*
import android.graphics.Color

class SettingsActivity : Activity() {
    private val ink = Color.rgb(30, 34, 43)
    private val muted = Color.rgb(112, 119, 132)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dark = LauncherPrefs.darkMode(this)
        val bg = if (dark) Color.rgb(20, 22, 28) else Color.rgb(245, 246, 250)
        val fg = if (dark) Color.WHITE else ink
        window.statusBarColor = bg
        window.navigationBarColor = bg
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(22), dp(20), dp(20))
            setBackgroundColor(bg)
        }
        root.addView(TextView(this).apply {
            text = "Personalisation"
            textSize = 27f
            setTextColor(fg)
            setTypeface(null, android.graphics.Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "Make your home screen feel right"
            textSize = 14f
            setTextColor(muted)
            setPadding(0, dp(5), 0, dp(20))
        })
        addChoice(root, "App grid columns", listOf("4", "5", "6"), LauncherPrefs.columns(this).toString(), fg) {
            LauncherPrefs.setColumns(this, it.toInt()); toastAndFinish()
        }
        addChoice(root, "App icon size", listOf("44", "48", "52", "56", "64", "72"), LauncherPrefs.iconSize(this).toString(), fg) {
            LauncherPrefs.setIconSize(this, it.toInt()); toastAndFinish()
        }
        addChoice(root, "App sorting", listOf("Name", "Package"), if (LauncherPrefs.sortOrder(this) == "name") "Name" else "Package", fg) {
            LauncherPrefs.setSortOrder(this, if (it == "Name") "name" else "package"); toastAndFinish()
        }
        root.addView(Switch(this).apply {
            text = "Show app names"
            textSize = 16f
            setTextColor(fg)
            isChecked = LauncherPrefs.showLabels(this@SettingsActivity)
            setOnCheckedChangeListener { _, checked -> LauncherPrefs.setShowLabels(this@SettingsActivity, checked) }
            setPadding(0, dp(12), 0, dp(12))
        })
        root.addView(Switch(this).apply {
            text = "Dark appearance"
            textSize = 16f
            setTextColor(fg)
            isChecked = dark
            setOnCheckedChangeListener { _, checked -> LauncherPrefs.setDarkMode(this@SettingsActivity, checked); recreate() }
            setPadding(0, dp(12), 0, dp(12))
        })
        root.addView(TextView(this).apply {
            text = "Note: Ye settings sirf launcher ko badalti hain. MIUI SystemUI, notification shade ya control center ko modify nahi karti."
            textSize = 12f
            setTextColor(muted)
            setPadding(0, dp(24), 0, 0)
        })
        val scroll = ScrollView(this).apply { addView(root) }
        setContentView(scroll)
    }

    private fun addChoice(parent: LinearLayout, title: String, values: List<String>, selected: String, color: Int, onSelect: (String) -> Unit) {
        parent.addView(TextView(this).apply { text = title; textSize = 16f; setTypeface(null, android.graphics.Typeface.BOLD); setTextColor(color); setPadding(0, dp(12), 0, dp(6)) })
        val spinner = Spinner(this)
        val adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, values)
        spinner.adapter = adapter
        var firstSelection = true
        spinner.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: android.widget.AdapterView<*>?) {}
            override fun onItemSelected(parent: android.widget.AdapterView<*>?, view: android.view.View?, position: Int, id: Long) {
                if (firstSelection) { firstSelection = false; return }
                onSelect(values[position])
            }
        }
        spinner.setSelection(values.indexOf(selected).coerceAtLeast(0))
        parent.addView(spinner)
    }
    private fun toastAndFinish() { Toast.makeText(this, "Setting saved. Home screen par wapas jaakar dekhein.", Toast.LENGTH_SHORT).show(); finish() }
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}
