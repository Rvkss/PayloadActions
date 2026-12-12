package com.rvkss.miuioneui

import android.content.Intent
import android.app.AlertDialog
import android.widget.EditText
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    private data class AppEntry(val label: String, val packageName: String, val icon: Drawable)
    private lateinit var appsGrid: GridLayout
    private lateinit var searchBox: EditText
    private lateinit var countText: TextView
    private var allApps = listOf<AppEntry>()
    private var dark = false
    private val bg get() = if (dark) Color.rgb(17, 19, 25) else Color.rgb(242, 245, 250)
    private val surface get() = if (dark) Color.rgb(34, 38, 47) else Color.WHITE
    private val ink get() = if (dark) Color.WHITE else Color.rgb(28, 33, 43)
    private val muted get() = if (dark) Color.rgb(174, 180, 193) else Color.rgb(112, 119, 133)
    private val accent = Color.rgb(49, 119, 244)

    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); buildHomeScreen(); loadApps() }
    override fun onResume() {
        super.onResume()
        if (::appsGrid.isInitialized) {
            val savedDark = LauncherPrefs.darkMode(this)
            if (savedDark != dark) { recreate(); return }
            showApps(searchBox.text.toString())
        }
    }
    private fun applyBars() {
        window.statusBarColor = bg; window.navigationBarColor = bg
        window.decorView.systemUiVisibility = if (dark) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
    }
    private fun buildHomeScreen() {
        dark = LauncherPrefs.darkMode(this); applyBars()
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(bg); setPadding(dp(18), dp(14), dp(18), dp(8)) }
        val scroll = ScrollView(this).apply { isFillViewport = true; clipToPadding = false }
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val header = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val titles = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; layoutParams = LinearLayout.LayoutParams(0, -2, 1f) }
        titles.addView(TextView(this).apply { text = "YOUR SPACE"; textSize = 11f; letterSpacing = .12f; setTextColor(muted) })
        titles.addView(TextView(this).apply { text = "Home"; textSize = 29f; setTypeface(null, Typeface.BOLD); setTextColor(ink) })
        val settings = TextView(this).apply { text = "⚙"; textSize = 25f; gravity = Gravity.CENTER; setTextColor(ink); background = rounded(surface, 18); setOnClickListener { startActivity(Intent(this@MainActivity, SettingsActivity::class.java)) } }
        header.addView(titles); header.addView(settings, LinearLayout.LayoutParams(dp(48), dp(48))); content.addView(header)
        val clockCard = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(Color.rgb(43, 111, 232), Color.rgb(91, 151, 250))).apply { cornerRadius = dp(28).toFloat() }; setPadding(dp(22), dp(16), dp(22), dp(16)); elevation = dp(3).toFloat() }
        clockCard.addView(TextClock(this).apply { format12Hour = "h:mm"; format24Hour = "HH:mm"; textSize = 52f; gravity = Gravity.START; setTypeface(null, Typeface.BOLD); setTextColor(Color.WHITE) })
        clockCard.addView(TextClock(this).apply { format12Hour = "EEEE, d MMMM"; format24Hour = "EEEE, d MMMM"; textSize = 14f; gravity = Gravity.START; setTextColor(Color.rgb(232, 240, 255)) })
        content.addView(clockCard, LinearLayout.LayoutParams(-1, dp(142)).apply { topMargin = dp(20); bottomMargin = dp(20) })
        searchBox = EditText(this).apply { hint = "⌕   Search apps"; textSize = 15f; maxLines = 1; setSingleLine(true); setTextColor(ink); setHintTextColor(muted); setPadding(dp(18), 0, dp(18), 0); background = rounded(surface, 26); elevation = dp(2).toFloat(); inputType = android.text.InputType.TYPE_CLASS_TEXT }
        content.addView(searchBox, LinearLayout.LayoutParams(-1, dp(54)).apply { bottomMargin = dp(16) })
        val section = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        section.addView(TextView(this).apply { text = "All apps"; textSize = 21f; setTypeface(null, Typeface.BOLD); setTextColor(ink) }, LinearLayout.LayoutParams(0, dp(42), 1f))
        countText = TextView(this).apply { textSize = 12f; setTextColor(muted) }
        section.addView(countText)
        section.addView(TextView(this).apply {
            text = "  Folders  "; textSize = 13f; setTextColor(accent); gravity = Gravity.CENTER
            setOnClickListener { showFolders() }
        })
        content.addView(section)
        appsGrid = GridLayout(this).apply { columnCount = LauncherPrefs.columns(this@MainActivity); useDefaultMargins = false; alignmentMode = GridLayout.ALIGN_BOUNDS }
        content.addView(appsGrid, LinearLayout.LayoutParams(-1, -2))
        content.addView(TextView(this).apply { text = "MIUI ONE UI LAUNCHER"; textSize = 10f; letterSpacing = .16f; gravity = Gravity.CENTER; setTextColor(muted); setPadding(0, dp(22), 0, dp(16)) })
        scroll.addView(content); root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f)); setContentView(root)
        searchBox.addTextChangedListener(object : TextWatcher { override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}; override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) { showApps(s?.toString().orEmpty()) }; override fun afterTextChanged(s: Editable?) {} })
    }
    private fun loadApps() {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        allApps = packageManager.queryIntentActivities(intent, 0).mapNotNull { info -> try { AppEntry(info.loadLabel(packageManager).toString(), info.activityInfo.packageName, info.loadIcon(packageManager)) } catch (_: Exception) { null } }.distinctBy { it.packageName }
        showApps("")
    }
    private fun showApps(query: String) {
        if (!::appsGrid.isInitialized) return
        appsGrid.removeAllViews(); appsGrid.columnCount = LauncherPrefs.columns(this)
        val sorted = if (LauncherPrefs.sortOrder(this) == "name") allApps.sortedBy { it.label.lowercase() } else allApps.sortedBy { it.packageName }
        val filtered = sorted.filter { it.label.contains(query, true) }
        countText.text = "${filtered.size} apps"
        if (filtered.isEmpty()) { val empty = TextView(this).apply { text = "No apps found"; textSize = 15f; gravity = Gravity.CENTER; setTextColor(muted); setPadding(0, dp(35), 0, dp(35)) }; appsGrid.addView(empty, GridLayout.LayoutParams().apply { width = -1; height = -2; columnSpec = GridLayout.spec(0, appsGrid.columnCount) }); return }
        filtered.forEach { app ->
            val tile = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; setPadding(dp(3), dp(12), dp(3), dp(12)); isClickable = true; isFocusable = true; contentDescription = app.label
                setOnClickListener { packageManager.getLaunchIntentForPackage(app.packageName)?.let { startActivity(it) } }
                setOnLongClickListener {
                    AlertDialog.Builder(this@MainActivity)
                        .setTitle(app.label)
                        .setItems(arrayOf("Add to folder", "App info", "Remove from folder")) { _, which ->
                            when (which) {
                                0 -> chooseFolder(app)
                                1 -> try { startActivity(Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS).setData(android.net.Uri.parse("package:${app.packageName}"))) } catch (_: Exception) {}
                                2 -> { LauncherPrefs.setAppFolder(this@MainActivity, app.packageName, null); Toast.makeText(this@MainActivity, "Folder se hata diya", Toast.LENGTH_SHORT).show() }
                            }
                        }.show()
                    true
                }
            }
            tile.addView(ImageView(this).apply { setImageDrawable(app.icon); scaleType = ImageView.ScaleType.FIT_CENTER; background = rounded(surface, 16); clipToOutline = true; elevation = dp(2).toFloat() }, LinearLayout.LayoutParams(dp(LauncherPrefs.iconSize(this@MainActivity)), dp(LauncherPrefs.iconSize(this@MainActivity))))
            if (LauncherPrefs.showLabels(this)) tile.addView(TextView(this).apply { text = app.label; textSize = 11f; maxLines = 2; gravity = Gravity.CENTER; setTextColor(ink); ellipsize = android.text.TextUtils.TruncateAt.END }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(7) })
            appsGrid.addView(tile, GridLayout.LayoutParams().apply { width = 0; height = -2; columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f); setMargins(dp(2), dp(2), dp(2), dp(2)) })
        }
    }

    private fun chooseFolder(app: AppEntry) {
        val existing = LauncherPrefs.folderNames(this)
        val options = existing + "＋ Create new folder"
        if (options.isEmpty()) { createFolder(app); return }
        AlertDialog.Builder(this).setTitle("Choose folder").setItems(options.toTypedArray()) { _, which ->
            if (which == existing.size) createFolder(app)
            else { LauncherPrefs.setAppFolder(this, app.packageName, existing[which]); Toast.makeText(this, "${existing[which]} mein add ho gaya", Toast.LENGTH_SHORT).show() }
        }.show()
    }

    private fun createFolder(app: AppEntry) {
        val field = EditText(this).apply { hint = "Folder name"; setSingleLine(true); setPadding(dp(20), dp(12), dp(20), dp(12)) }
        AlertDialog.Builder(this).setTitle("New folder").setView(field)
            .setNegativeButton("Cancel", null)
            .setPositiveButton("Create") { _, _ ->
                val name = field.text.toString().trim()
                if (name.isNotEmpty()) { LauncherPrefs.setAppFolder(this, app.packageName, name); Toast.makeText(this, "Folder created", Toast.LENGTH_SHORT).show() }
                else Toast.makeText(this, "Folder name likhein", Toast.LENGTH_SHORT).show()
            }.show()
    }

    private fun showFolders() {
        val mapping = LauncherPrefs.appFolders(this)
        val names = mapping.values.distinct().sorted()
        if (names.isEmpty()) { AlertDialog.Builder(this).setTitle("Folders").setMessage("Abhi koi folder nahi hai. Kisi app ko long-press karke Add to folder chunein.").setPositiveButton("OK", null).show(); return }
        AlertDialog.Builder(this).setTitle("Your folders").setItems(names.toTypedArray()) { _, index ->
            val folder = names[index]
            val members = allApps.filter { mapping[it.packageName] == folder }
            AlertDialog.Builder(this).setTitle(folder).setItems(members.map { it.label }.toTypedArray()) { _, appIndex ->
                members.getOrNull(appIndex)?.let { packageManager.getLaunchIntentForPackage(it.packageName)?.let(::startActivity) }
            }.setPositiveButton("Done", null).show()
        }.setPositiveButton("Close", null).show()
    }

    private fun rounded(color: Int, radius: Int) = GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }
    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()
}
