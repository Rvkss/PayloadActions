package com.rvkss.miuioneui

import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.graphics.drawable.Drawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.animation.DecelerateInterpolator
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import kotlin.math.max

class MainActivity : AppCompatActivity() {
    private data class AppEntry(val label: String, val packageName: String, val icon: Drawable)

    private lateinit var root: LinearLayout
    private lateinit var appsGrid: GridLayout
    private lateinit var searchBox: EditText
    private lateinit var countText: TextView
    private lateinit var sectionTitle: TextView
    private var allApps: List<AppEntry> = emptyList()
    private var showingFolders = false
    private var dark = false

    private val bg get() = if (dark) Color.rgb(13, 17, 25) else Color.rgb(242, 245, 251)
    private val surface get() = if (dark) Color.rgb(29, 36, 49) else Color.WHITE
    private val surface2 get() = if (dark) Color.rgb(39, 48, 64) else Color.rgb(232, 237, 248)
    private val ink get() = if (dark) Color.rgb(246, 248, 255) else Color.rgb(27, 35, 52)
    private val muted get() = if (dark) Color.rgb(166, 178, 198) else Color.rgb(111, 122, 145)
    private val accent get() = if (dark) Color.rgb(164, 185, 255) else Color.rgb(76, 103, 190)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        dark = LauncherPrefs.darkMode(this)
        buildHomeScreen()
        loadApps()
    }

    override fun onResume() {
        super.onResume()
        if (::appsGrid.isInitialized) {
            val savedDark = LauncherPrefs.darkMode(this)
            if (savedDark != dark) {
                recreate()
                return
            }
            if (::searchBox.isInitialized) renderContent(searchBox.text.toString())
        }
    }

    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()

    private fun rounded(color: Int, radius: Int, stroke: Int = Color.TRANSPARENT): GradientDrawable =
        GradientDrawable().apply {
            setColor(color)
            cornerRadius = dp(radius).toFloat()
            if (stroke != Color.TRANSPARENT) setStroke(dp(1), stroke)
        }

    private fun applyBars() {
        window.statusBarColor = bg
        window.navigationBarColor = bg
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility =
            if (dark) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
    }

    private fun makeText(
        value: String,
        size: Float,
        color: Int,
        bold: Boolean = false
    ) = TextView(this).apply {
        text = value
        textSize = size
        setTextColor(color)
        if (bold) setTypeface(typeface, Typeface.BOLD)
    }

    private fun buildHomeScreen() {
        applyBars()
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(bg)
            setPadding(dp(18), dp(14), dp(18), dp(8))
        }

        val scroll = ScrollView(this).apply {
            isFillViewport = true
            clipToPadding = false
            overScrollMode = View.OVER_SCROLL_NEVER
        }
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, dp(12))
        }

        val top = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val titleColumn = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
        }
        titleColumn.addView(makeText("YOUR PERSONAL SPACE", 10f, muted, true).apply { letterSpacing = .16f })
        titleColumn.addView(makeText("Good day", 29f, ink, true).apply { setPadding(0, dp(3), 0, 0) })
        val settings = makeText("⚙", 24f, ink, true).apply {
            gravity = Gravity.CENTER
            background = ripple(rounded(surface, 18))
            contentDescription = "Settings"
            setOnClickListener { startActivity(Intent(this@MainActivity, SettingsActivity::class.java)) }
        }
        top.addView(titleColumn)
        top.addView(settings, LinearLayout.LayoutParams(dp(50), dp(50)))
        content.addView(top)

        val clockCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            background = GradientDrawable(
                GradientDrawable.Orientation.TL_BR,
                if (dark) intArrayOf(Color.rgb(49, 66, 99), Color.rgb(31, 43, 65))
                else intArrayOf(Color.rgb(221, 231, 255), Color.rgb(245, 248, 255))
            ).apply { cornerRadius = dp(28).toFloat() }
            setPadding(dp(18), dp(18), dp(18), dp(18))
            elevation = dp(3).toFloat()
        }
        clockCard.addView(TextClock(this).apply {
            format12Hour = "h:mm"
            format24Hour = "HH:mm"
            textSize = 55f
            gravity = Gravity.CENTER
            setTypeface(typeface, Typeface.BOLD)
            setTextColor(if (dark) Color.WHITE else Color.rgb(37, 53, 88))
        })
        clockCard.addView(TextClock(this).apply {
            format12Hour = "EEEE  •  d MMMM"
            format24Hour = "EEEE  •  d MMMM"
            textSize = 13f
            gravity = Gravity.CENTER
            setTextColor(if (dark) Color.rgb(213, 224, 246) else Color.rgb(87, 105, 143))
        })
        content.addView(clockCard, LinearLayout.LayoutParams(-1, dp(158)).apply {
            topMargin = dp(18)
            bottomMargin = dp(18)
        })

        searchBox = EditText(this).apply {
            hint = "Search apps"
            textSize = 15f
            maxLines = 1
            setSingleLine(true)
            setTextColor(ink)
            setHintTextColor(muted)
            setPadding(dp(18), 0, dp(18), 0)
            background = ripple(rounded(surface, 19))
            elevation = dp(2).toFloat()
            inputType = android.text.InputType.TYPE_CLASS_TEXT
        }
        content.addView(searchBox, LinearLayout.LayoutParams(-1, dp(54)).apply {
            bottomMargin = dp(18)
        })

        val section = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        sectionTitle = makeText("Your apps", 21f, ink, true)
        sectionTitle.layoutParams = LinearLayout.LayoutParams(0, dp(42), 1f)
        countText = makeText("", 12f, muted)
        val folderButton = makeText("Folders", 13f, accent, true).apply {
            setPadding(dp(10), dp(8), dp(2), dp(8))
            setOnClickListener {
                showingFolders = !showingFolders
                renderContent(searchBox.text.toString())
            }
        }
        section.addView(sectionTitle)
        section.addView(countText)
        section.addView(folderButton)
        content.addView(section)

        appsGrid = GridLayout(this).apply {
            columnCount = LauncherPrefs.columns(this@MainActivity)
            alignmentMode = GridLayout.ALIGN_BOUNDS
            useDefaultMargins = false
        }
        content.addView(appsGrid, LinearLayout.LayoutParams(-1, -2))
        content.addView(makeText("MIUI ONE UI  •  PERSONAL EDITION", 9f, muted, true).apply {
            gravity = Gravity.CENTER
            letterSpacing = .14f
            setPadding(0, dp(24), 0, dp(12))
        })

        scroll.addView(content)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)

        searchBox.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                showingFolders = false
                renderContent(s?.toString().orEmpty())
            }
            override fun afterTextChanged(s: Editable?) = Unit
        })
    }

    private fun ripple(content: Drawable): Drawable =
        RippleDrawable(android.content.res.ColorStateList.valueOf(if (dark) 0x334F76C8 else 0x223E65B5), content, null)

    private fun loadApps() {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        allApps = packageManager.queryIntentActivities(intent, 0).mapNotNull { info ->
            try {
                AppEntry(
                    info.loadLabel(packageManager).toString(),
                    info.activityInfo.packageName,
                    info.loadIcon(packageManager)
                )
            } catch (_: Exception) { null }
        }.distinctBy { it.packageName }
        renderContent("")
    }

    private fun renderContent(query: String) {
        if (!::appsGrid.isInitialized) return
        appsGrid.removeAllViews()
        appsGrid.columnCount = LauncherPrefs.columns(this)
        if (showingFolders) {
            sectionTitle.text = "Your folders"
            renderFolders()
            return
        }
        sectionTitle.text = "Your apps"
        val sorted = if (LauncherPrefs.sortOrder(this) == "name")
            allApps.sortedBy { it.label.lowercase() } else allApps.sortedBy { it.packageName }
        val filtered = sorted.filter { it.label.contains(query, true) || it.packageName.contains(query, true) }
        countText.text = "${filtered.size} apps"
        if (filtered.isEmpty()) {
            appsGrid.addView(makeText("No apps found", 15f, muted).apply {
                gravity = Gravity.CENTER
                setPadding(0, dp(35), 0, dp(35))
            }, GridLayout.LayoutParams().apply {
                width = -1
                height = -2
                columnSpec = GridLayout.spec(0, appsGrid.columnCount)
            })
            return
        }
        filtered.forEachIndexed { index, app -> addAppTile(app, index) }
    }

    private fun addAppTile(app: AppEntry, index: Int) {
        val tile = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(3), dp(10), dp(3), dp(10))
            isClickable = true
            isFocusable = true
            contentDescription = app.label
            background = ripple(rounded(Color.TRANSPARENT, 18))
            setOnClickListener {
                animate().scaleX(.94f).scaleY(.94f).setDuration(75).withEndAction {
                    animate().scaleX(1f).scaleY(1f).setDuration(110).start()
                    packageManager.getLaunchIntentForPackage(app.packageName)?.let { startActivity(it) }
                }.start()
            }
            setOnLongClickListener {
                AlertDialog.Builder(this@MainActivity)
                    .setTitle(app.label)
                    .setItems(arrayOf("Add to folder", "App info", "Remove from folder")) { _, which ->
                        when (which) {
                            0 -> chooseFolder(app)
                            1 -> try {
                                startActivity(Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                                    .setData(android.net.Uri.parse("package:${app.packageName}")))
                            } catch (_: Exception) { }
                            2 -> {
                                LauncherPrefs.setAppFolder(this@MainActivity, app.packageName, null)
                                Toast.makeText(this@MainActivity, "Folder se hata diya", Toast.LENGTH_SHORT).show()
                            }
                        }
                    }.show()
                true
            }
        }
        val size = dp(LauncherPrefs.iconSize(this))
        tile.addView(ImageView(this).apply {
            setImageDrawable(app.icon)
            scaleType = ImageView.ScaleType.FIT_CENTER
        }, LinearLayout.LayoutParams(size, size))
        if (LauncherPrefs.showLabels(this)) {
            tile.addView(makeText(app.label, 11f, ink).apply {
                maxLines = 2
                gravity = Gravity.CENTER
                ellipsize = android.text.TextUtils.TruncateAt.END
            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(7) })
        }
        val lp = GridLayout.LayoutParams().apply {
            width = 0
            height = -2
            columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f)
            setMargins(dp(2), dp(2), dp(2), dp(2))
        }
        appsGrid.addView(tile, lp)
        tile.alpha = 0f
        tile.translationY = dp(8).toFloat()
        tile.animate().alpha(1f).translationY(0f).setStartDelay((index.coerceAtMost(12) * 18L))
            .setDuration(220).setInterpolator(DecelerateInterpolator()).start()
    }

    private fun renderFolders() {
        val mapping = LauncherPrefs.appFolders(this)
        val names = mapping.values.filter { it.isNotBlank() }.distinct().sorted()
        countText.text = "${names.size} folders"
        if (names.isEmpty()) {
            appsGrid.addView(makeText("No folders yet\nLong-press an app to create one.", 14f, muted).apply {
                gravity = Gravity.CENTER
                setPadding(0, dp(35), 0, dp(35))
            }, GridLayout.LayoutParams().apply {
                width = -1
                height = -2
                columnSpec = GridLayout.spec(0, appsGrid.columnCount)
            })
            return
        }
        names.forEachIndexed { index, folder ->
            val members = allApps.filter { mapping[it.packageName] == folder }
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                background = ripple(rounded(surface, 20))
                setPadding(dp(8), dp(14), dp(8), dp(14))
                setOnClickListener { openFolder(folder, members) }
                setOnLongClickListener {
                    AlertDialog.Builder(this@MainActivity).setTitle(folder)
                        .setItems(arrayOf("Open", "Rename", "Delete folder")) { _, action ->
                            when (action) {
                                0 -> openFolder(folder, members)
                                1 -> renameFolder(folder, members)
                                2 -> members.forEach { LauncherPrefs.setAppFolder(this@MainActivity, it.packageName, null) }
                            }
                        }.show()
                    true
                }
            }
            val preview = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER
            }
            members.take(4).forEach { member ->
                preview.addView(ImageView(this).apply {
                    setImageDrawable(member.icon)
                    scaleType = ImageView.ScaleType.FIT_CENTER
                }, LinearLayout.LayoutParams(dp(28), dp(28)).apply {
                    setMargins(dp(2), 0, dp(2), 0)
                })
            }
            card.addView(preview, LinearLayout.LayoutParams(-1, dp(36)))
            card.addView(makeText(folder, 13f, ink, true).apply {
                gravity = Gravity.CENTER
                maxLines = 1
                ellipsize = android.text.TextUtils.TruncateAt.END
            })
            card.addView(makeText("${members.size} apps", 10f, muted).apply { gravity = Gravity.CENTER })
            appsGrid.addView(card, GridLayout.LayoutParams().apply {
                width = 0
                height = dp(112)
                columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f)
                setMargins(dp(4), dp(4), dp(4), dp(4))
            })
            card.alpha = 0f
            card.animate().alpha(1f).setStartDelay(index * 25L).setDuration(180).start()
        }
    }

    private fun openFolder(folder: String, members: List<AppEntry>) {
        if (members.isEmpty()) return
        AlertDialog.Builder(this).setTitle(folder)
            .setItems(members.map { it.label }.toTypedArray()) { _, which ->
                members.getOrNull(which)?.let { app ->
                    packageManager.getLaunchIntentForPackage(app.packageName)?.let { startActivity(it) }
                }
            }.setPositiveButton("Done", null).show()
    }

    private fun chooseFolder(app: AppEntry) {
        val existing = LauncherPrefs.folderNames(this)
        val options = existing + "＋ Create new folder"
        AlertDialog.Builder(this).setTitle("Choose folder").setItems(options.toTypedArray()) { _, which ->
            if (which == existing.size) createFolder(app)
            else {
                LauncherPrefs.setAppFolder(this, app.packageName, existing[which])
                Toast.makeText(this, "Added to ${existing[which]}", Toast.LENGTH_SHORT).show()
                renderContent(searchBox.text.toString())
            }
        }.setNegativeButton("Cancel", null).show()
    }

    private fun createFolder(app: AppEntry) {
        val field = EditText(this).apply { hint = "Folder name"; setSingleLine(true) }
        AlertDialog.Builder(this).setTitle("Create folder").setView(field)
            .setNegativeButton("Cancel", null)
            .setPositiveButton("Create") { _, _ ->
                val name = field.text.toString().trim()
                if (name.isNotEmpty()) {
                    LauncherPrefs.setAppFolder(this, app.packageName, name)
                    Toast.makeText(this, "Folder created", Toast.LENGTH_SHORT).show()
                    renderContent(searchBox.text.toString())
                }
            }.show()
    }

    private fun renameFolder(oldName: String, members: List<AppEntry>) {
        val field = EditText(this).apply { setText(oldName); setSingleLine(true) }
        AlertDialog.Builder(this).setTitle("Rename folder").setView(field)
            .setNegativeButton("Cancel", null)
            .setPositiveButton("Save") { _, _ ->
                val newName = field.text.toString().trim()
                if (newName.isNotEmpty()) {
                    members.forEach { LauncherPrefs.setAppFolder(this, it.packageName, newName) }
                    renderContent("")
                }
            }.show()
    }
}
