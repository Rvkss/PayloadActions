package com.rvkss.miuioneui

import android.app.Activity
import android.os.Bundle
import android.content.Intent
import android.provider.Settings
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.View
import android.widget.*

class SettingsActivity : Activity() {
    private var dark = false
    private val muted = Color.rgb(112, 124, 146)
    private val ink = Color.rgb(30, 38, 55)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        dark = LauncherPrefs.darkMode(this)
        val bg = if (dark) Color.rgb(12, 16, 25) else Color.rgb(241, 244, 250)
        val surface = if (dark) Color.rgb(27, 35, 49) else Color.WHITE
        val fg = if (dark) Color.WHITE else ink
        window.statusBarColor = bg
        window.navigationBarColor = bg
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = if (dark) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(22), dp(20), dp(30))
            setBackgroundColor(bg)
        }
        root.addView(TextView(this).apply {
            text = "Personalization"; textSize = 28f; setTextColor(fg); setTypeface(null, Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "Shape your home screen"; textSize = 14f; setTextColor(muted)
            setPadding(0, dp(5), 0, dp(20))
        })
        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply { setColor(surface); cornerRadius = dp(24).toFloat() }
            setPadding(dp(16), dp(10), dp(16), dp(10)); elevation = dp(2).toFloat()
        }
        addChoice(panel, "App grid columns", listOf("3", "4", "5", "6"),
            LauncherPrefs.columns(this).toString(), fg) {
            LauncherPrefs.setColumns(this, it.toInt()); saved()
        }
        addChoice(panel, "App grid rows", listOf("3", "4", "5", "6", "7"),
            LauncherPrefs.rows(this).toString(), fg) {
            LauncherPrefs.setRows(this, it.toInt()); saved()
        }
        addChoice(panel, "App icon size", listOf("40", "48", "50", "56", "64", "72"),
            LauncherPrefs.iconSize(this).toString(), fg) {
            LauncherPrefs.setIconSize(this, it.toInt()); saved()
        }
        addChoice(panel, "Icon shape", listOf("rounded", "circle", "square"),
            LauncherPrefs.iconShape(this), fg) {
            LauncherPrefs.setIconShape(this, it); saved()
        }
        addChoice(panel, "Accent color", listOf("blue", "purple", "green", "orange", "pink"),
            LauncherPrefs.accentColor(this), fg) {
            LauncherPrefs.setAccentColor(this, it); saved()
        }
        val iconPacks = IconPackManager.installedPacks(this)
        fun packLabel(pack: IconPackManager.IconPack) = pack.label + " (" + pack.packageName + ")"
        val packLabels = listOf("System default") + iconPacks.map { packLabel(it) }
        val currentPackLabel = iconPacks.firstOrNull { it.packageName == LauncherPrefs.iconPack(this) }
            ?.let { packLabel(it) } ?: "System default"
        addChoice(panel, "Icon pack", packLabels, currentPackLabel, fg) { selected ->
            val selectedPack = iconPacks.firstOrNull { packLabel(it) == selected }?.packageName.orEmpty()
            LauncherPrefs.setIconPack(this, selectedPack)
            saved()
        }
        panel.addView(makeSwitch("Show notification badges", LauncherPrefs.showNotificationBadges(this), fg) {
            LauncherPrefs.setShowNotificationBadges(this, it)
            Toast.makeText(this, "Badge setting saved", Toast.LENGTH_SHORT).show()
        })
        addChoice(panel, "App sorting", listOf("name", "package"),
            LauncherPrefs.sortOrder(this), fg) {
            LauncherPrefs.setSortOrder(this, it); saved()
        }
        addChoice(panel, "Icon animation", listOf("Off", "Fast", "Normal", "Slow"),
            when (LauncherPrefs.animationDuration(this)) {
                0 -> "Off"; in 1..140 -> "Fast"; in 141..220 -> "Normal"; else -> "Slow"
            }, fg) {
            LauncherPrefs.setAnimationDuration(this, when (it) {
                "Off" -> 0; "Fast" -> 120; "Slow" -> 280; else -> 190
            }); saved()
        }
        panel.addView(makeSwitch("Show app names", LauncherPrefs.showLabels(this), fg) {
            LauncherPrefs.setShowLabels(this, it)
        })
        panel.addView(makeSwitch("Dark appearance", dark, fg) {
            LauncherPrefs.setDarkMode(this, it); recreate()
        })
        panel.addView(makeSwitch("Root swipe gestures (notification / quick settings)", LauncherPrefs.rootGestures(this), fg) {
            LauncherPrefs.setRootGestures(this, it)
            Toast.makeText(this, "Gesture setting saved", Toast.LENGTH_SHORT).show()
        })
        panel.addView(makeSwitch("Swipe down anywhere to open notifications", LauncherPrefs.rootSwipeAnywhere(this), fg) {
            LauncherPrefs.setRootSwipeAnywhere(this, it)
            Toast.makeText(this, "Gesture setting saved", Toast.LENGTH_SHORT).show()
        })
        panel.addView(makeSwitch("Show root-powered Lock shortcut", LauncherPrefs.lockShortcut(this), fg) {
            LauncherPrefs.setLockShortcut(this, it)
            Toast.makeText(this, "Shortcut setting saved", Toast.LENGTH_SHORT).show()
        })
        root.addView(panel)
        root.addView(TextView(this).apply { text = "NOTIFICATION BADGES"; textSize = 10f; letterSpacing = .16f; setTypeface(null, Typeface.BOLD); setTextColor(muted); setPadding(dp(4), dp(24), 0, dp(8)) })
        root.addView(TextView(this).apply { text = "Show unread notification counts on app icons. Android requires notification access."; textSize = 13f; setTextColor(muted); setPadding(dp(4), 0, dp(4), dp(8)) })
        val notificationAccessEnabled = androidx.core.app.NotificationManagerCompat.getEnabledListenerPackages(this).contains(packageName)
        root.addView(TextView(this).apply {
            text = if (notificationAccessEnabled) "Status: notification access enabled" else "Status: permission not granted"
            textSize = 13f; setTextColor(if (notificationAccessEnabled) Color.rgb(35, 145, 90) else muted)
            setPadding(dp(4), 0, dp(4), dp(8))
        })
        root.addView(Button(this).apply {
            text = if (notificationAccessEnabled) "Manage notification access" else "Enable notification access"
            setOnClickListener { try { startActivity(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)) } catch (_: Exception) { Toast.makeText(this@SettingsActivity, "Notification access settings unavailable", Toast.LENGTH_LONG).show() } }
        })
        root.addView(TextView(this).apply {
            text = "ROOT / MAGISK"; textSize = 10f; letterSpacing = .16f
            setTypeface(null, Typeface.BOLD); setTextColor(muted)
            setPadding(dp(4), dp(24), 0, dp(8))
        })
        root.addView(TextView(this).apply {
            text = "Optional advanced integration. Root is checked only when you tap the button; no system files are changed."
            textSize = 13f; setTextColor(muted); setPadding(dp(4), 0, dp(4), dp(8))
        })
        root.addView(Button(this).apply {
            text = "Check Magisk root access"
            setOnClickListener {
                isEnabled = false
                text = "Checking root access…"
                Thread {
                    val result = try {
                        val process = Runtime.getRuntime().exec(arrayOf("su", "-c", "id"))
                        val output = process.inputStream.bufferedReader().use { it.readText() }
                        process.waitFor() == 0 && output.contains("uid=0")
                    } catch (_: Exception) { false }
                    runOnUiThread {
                        isEnabled = true
                        text = "Check Magisk root access"
                        Toast.makeText(this@SettingsActivity,
                            if (result) "Magisk root access granted" else "Root access not granted or Magisk unavailable",
                            Toast.LENGTH_LONG).show()
                    }
                }.start()
            }
        })
        root.addView(TextView(this).apply {
            text = "APP MANAGEMENT"; textSize = 10f; letterSpacing = .16f
            setTypeface(null, Typeface.BOLD); setTextColor(muted)
            setPadding(dp(4), dp(24), 0, dp(8))
        })
        val hidden = LauncherPrefs.hiddenApps(this)
        root.addView(TextView(this).apply {
            text = if (hidden.isEmpty()) "No hidden apps" else "${hidden.size} hidden app(s). You can restore them below."
            textSize = 13f; setTextColor(muted); setPadding(dp(4), 0, 0, dp(8))
        })
        if (hidden.isNotEmpty()) {
            val pm = packageManager
            hidden.forEach { pkg ->
                val appName = try { pm.getApplicationLabel(pm.getApplicationInfo(pkg, 0)).toString() } catch (_: Exception) { pkg }
                val row = LinearLayout(this).apply { gravity = android.view.Gravity.CENTER_VERTICAL }
                row.addView(TextView(this).apply { text = appName; textSize = 14f; setTextColor(fg) },
                    LinearLayout.LayoutParams(0, dp(48), 1f))
                row.addView(Button(this).apply {
                    text = "Show"; setOnClickListener {
                        LauncherPrefs.setHidden(this@SettingsActivity, pkg, false)
                        Toast.makeText(this@SettingsActivity, "App restored", Toast.LENGTH_SHORT).show()
                        recreate()
                    }
                })
                root.addView(row)
            }
        }
        root.addView(TextView(this).apply {
            text = "ABOUT"; textSize = 10f; letterSpacing = .16f
            setTypeface(null, Typeface.BOLD); setTextColor(muted)
            setPadding(dp(4), dp(24), 0, dp(8))
        })
        root.addView(TextView(this).apply {
            text = "MIUI 14 Launcher 2.8\nDesigned for Redmi Note 10T 5G on Android 13 / MIUI 14. Standalone launcher; Xiaomi system components remain untouched."
            textSize = 13f; setTextColor(muted); setPadding(dp(4), 0, dp(4), 0)
        })
        setContentView(ScrollView(this).apply { addView(root) })
    }

    private fun makeSwitch(title: String, checked: Boolean, color: Int, changed: (Boolean) -> Unit) =
        Switch(this).apply {
            text = title; textSize = 15f; setTextColor(color); isChecked = checked
            setPadding(0, dp(10), 0, dp(10))
            setOnCheckedChangeListener { _, value -> changed(value) }
        }

    private fun addChoice(parent: LinearLayout, title: String, values: List<String>,
                          selected: String, color: Int, onSelect: (String) -> Unit) {
        parent.addView(TextView(this).apply {
            text = title; textSize = 15f; setTypeface(null, Typeface.BOLD)
            setTextColor(color); setPadding(0, dp(12), 0, dp(5))
        })
        val spinner = Spinner(this)
        spinner.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, values)
        var initial = true
        spinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: android.widget.AdapterView<*>?) = Unit
            override fun onItemSelected(parent: android.widget.AdapterView<*>?, view: View?, position: Int, id: Long) {
                if (initial) initial = false else onSelect(values[position])
            }
        }
        spinner.setSelection(values.indexOf(selected).coerceAtLeast(0))
        parent.addView(spinner)
    }
    private fun saved() = Toast.makeText(this, "Saved. Home screen par wapas jaayein.", Toast.LENGTH_SHORT).show()
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}
