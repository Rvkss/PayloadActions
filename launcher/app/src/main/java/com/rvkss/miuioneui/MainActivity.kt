package com.rvkss.miuioneui

import android.app.AlertDialog
import android.appwidget.AppWidgetHost
import android.appwidget.AppWidgetManager
import android.content.Intent
import android.graphics.Color
import android.graphics.Outline
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.ViewOutlineProvider
import android.view.animation.DecelerateInterpolator
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import kotlin.math.abs
import java.util.concurrent.TimeUnit

class MainActivity : AppCompatActivity() {
    private data class AppEntry(val label: String, val packageName: String, val icon: Drawable, val activityName: String)
    private lateinit var root: LinearLayout
    private lateinit var content: LinearLayout
    private lateinit var appsGrid: GridLayout
    private lateinit var searchBox: EditText
    private lateinit var sectionTitle: TextView
    private lateinit var countText: TextView
    private lateinit var widgetContainer: LinearLayout
    private lateinit var modeButton: TextView
    private lateinit var favoritesRow: LinearLayout
    private lateinit var pageIndicator: TextView
    private var pageIndex = 0
    private var swipeStartX = 0f
    private var swipeStartY = 0f
    private var swipePointerCount = 1
    private var allApps: List<AppEntry> = emptyList()
    private var showingAll = false
    private var dark = false
    private var pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
    private val widgetHost by lazy { AppWidgetHost(this, 2048) }
    private val widgetManager by lazy { AppWidgetManager.getInstance(this) }
    private val badgeReceiver = object : android.content.BroadcastReceiver() {
        override fun onReceive(context: android.content.Context?, intent: Intent?) {
            if (::searchBox.isInitialized) renderApps(searchBox.text.toString())
        }
    }

    private val bg get() = if (dark) Color.rgb(12, 16, 25) else Color.rgb(241, 244, 250)
    private val surface get() = if (dark) Color.rgb(27, 35, 49) else Color.WHITE
    private val ink get() = if (dark) Color.rgb(246, 248, 255) else Color.rgb(27, 35, 52)
    private val muted get() = if (dark) Color.rgb(164, 177, 198) else Color.rgb(111, 122, 145)
    private val accent get() = when (LauncherPrefs.accentColor(this)) {
        "purple" -> if (dark) Color.rgb(196, 174, 255) else Color.rgb(119, 78, 181)
        "green" -> if (dark) Color.rgb(133, 226, 178) else Color.rgb(36, 132, 94)
        "orange" -> if (dark) Color.rgb(255, 190, 130) else Color.rgb(190, 105, 35)
        "pink" -> if (dark) Color.rgb(255, 169, 207) else Color.rgb(183, 67, 116)
        else -> if (dark) Color.rgb(165, 190, 255) else Color.rgb(68, 96, 181)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        dark = LauncherPrefs.darkMode(this)
        buildScreen()
        loadApps()
    }

    override fun onResume() {
        super.onResume()
        if (::appsGrid.isInitialized) {
            val nextDark = LauncherPrefs.darkMode(this)
            if (nextDark != dark) { recreate(); return }
            loadApps()
        }
    }

    override fun onStart() {
        super.onStart()
        try { widgetHost.startListening() } catch (_: Exception) { }
        try {
            androidx.core.content.ContextCompat.registerReceiver(
                this, badgeReceiver,
                android.content.IntentFilter(LauncherNotificationListener.ACTION_BADGES_UPDATED),
                androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED
            )
        } catch (_: Exception) { }
        if (::widgetContainer.isInitialized) renderWidgets()
    }

    override fun onStop() {
        try { unregisterReceiver(badgeReceiver) } catch (_: Exception) { }
        try { widgetHost.stopListening() } catch (_: Exception) { }
        super.onStop()
    }

    override fun dispatchTouchEvent(event: MotionEvent): Boolean {
        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                swipeStartX = event.x
                swipeStartY = event.y
                swipePointerCount = 1
            }
            MotionEvent.ACTION_POINTER_DOWN -> {
                swipePointerCount = event.pointerCount
            }
            MotionEvent.ACTION_UP -> {
                val dx = event.x - swipeStartX
                val dy = event.y - swipeStartY
                val rootSwipeAllowed = swipePointerCount >= 2 || swipeStartY < dp(80) || LauncherPrefs.rootSwipeAnywhere(this)
                if (LauncherPrefs.rootGestures(this) && dy > dp(130) && abs(dx) < dp(90) && rootSwipeAllowed) {
                    expandSystemPanel(swipePointerCount >= 2)
                }
                if (::appsGrid.isInitialized && abs(dx) > dp(72) && abs(dy) < dp(90)) {
                    val hidden = LauncherPrefs.hiddenApps(this)
                    val foldered = LauncherPrefs.appFolders(this)
                    val query = if (::searchBox.isInitialized) searchBox.text.toString() else ""
                    val visibleApps = allApps.count { app ->
                        val matchesQuery = query.isBlank() || app.label.contains(query, true) || app.packageName.contains(query, true)
                        app.packageName !in hidden && matchesQuery &&
                            (app.packageName !in foldered || (query.isNotBlank() && matchesQuery))
                    }
                    val visibleFolders = if (query.isBlank()) foldered.values.filter { it.isNotBlank() }.distinct()
                        .count { folder -> allApps.any { it.packageName !in hidden && foldered[it.packageName] == folder } } else 0
                    val visible = visibleApps + visibleFolders
                    val pageSize = (LauncherPrefs.columns(this) * LauncherPrefs.rows(this)).coerceAtLeast(1)
                    val lastPage = maxOf(0, (visible - 1) / pageSize)
                    val next = if (dx < 0) (pageIndex + 1).coerceAtMost(lastPage)
                        else (pageIndex - 1).coerceAtLeast(0)
                    if (next != pageIndex) {
                        pageIndex = next
                        renderApps(query)
                    }
                }
            }
        }
        return super.dispatchTouchEvent(event)
    }

    private fun lockScreen() {
        Thread {
            val locked = try {
                val process = Runtime.getRuntime().exec(arrayOf("su", "-c", "input keyevent 26"))
                val completed = process.waitFor(5, TimeUnit.SECONDS)
                if (!completed) {
                    process.destroyForcibly()
                    false
                } else process.exitValue() == 0
            } catch (_: Exception) { false }
            if (!locked) runOnUiThread {
                Toast.makeText(this, "Magisk root access nahi mila. Root permission allow karein.", Toast.LENGTH_LONG).show()
            }
        }.start()
    }

    private fun expandSystemPanel(quickSettings: Boolean) {
        val command = if (quickSettings) "cmd statusbar expand-settings"
            else "cmd statusbar expand-notifications"
        Thread {
            val granted = try {
                val process = Runtime.getRuntime().exec(arrayOf("su", "-c", command))
                val completed = process.waitFor(5, TimeUnit.SECONDS)
                if (!completed) {
                    process.destroyForcibly()
                    false
                } else {
                    process.inputStream.bufferedReader().use { it.readText() }
                    process.exitValue() == 0
                }
            } catch (_: Exception) { false }
            runOnUiThread {
                if (!granted) Toast.makeText(
                    this,
                    "Magisk root permission nahi mila. Magisk mein access allow karein.",
                    Toast.LENGTH_LONG
                ).show()
            }
        }.start()
    }

    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()

    private fun shapeIcon(image: ImageView, size: Int) {
        val shape = LauncherPrefs.iconShape(this)
        if (shape == "square") {
            image.clipToOutline = false
            image.background = null
            return
        }
        image.clipToOutline = true
        image.outlineProvider = object : ViewOutlineProvider() {
            override fun getOutline(view: View, outline: Outline) {
                if (shape == "circle") outline.setOval(0, 0, size, size)
                else outline.setRoundRect(0, 0, size, size, size * 0.28f)
            }
        }
    }
    private fun rounded(color: Int, radius: Int, stroke: Int = Color.TRANSPARENT) =
        GradientDrawable().apply {
            setColor(color); cornerRadius = dp(radius).toFloat()
            if (stroke != Color.TRANSPARENT) setStroke(dp(1), stroke)
        }
    private fun ripple(drawable: Drawable) = RippleDrawable(
        android.content.res.ColorStateList.valueOf(if (dark) 0x334F76C8 else 0x223E65B5), drawable, null
    )
    private fun label(text: String, size: Float, color: Int, bold: Boolean = false) =
        TextView(this).apply {
            this.text = text; textSize = size; setTextColor(color)
            if (bold) setTypeface(typeface, Typeface.BOLD)
        }

    private fun applyBars() {
        window.statusBarColor = bg
        window.navigationBarColor = bg
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = if (dark) 0 else
            View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
    }

    private fun buildScreen() {
        applyBars()
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(bg)
            setPadding(dp(18), dp(12), dp(18), dp(8))
        }
        val scroll = ScrollView(this).apply {
            isFillViewport = true
            clipToPadding = false
            overScrollMode = View.OVER_SCROLL_NEVER
        }
        content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, 0, 0, dp(20))
        }

        val header = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val heading = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
        }
        heading.addView(label("PERSONAL EDITION", 10f, muted, true).apply { letterSpacing = .18f })
        heading.addView(label("Good day", 28f, ink, true).apply { setPadding(0, dp(3), 0, 0) })
        val settings = label("⚙", 23f, ink, true).apply {
            gravity = Gravity.CENTER; background = ripple(rounded(surface, 18))
            contentDescription = "Settings"
            setOnClickListener { startActivity(Intent(this@MainActivity, SettingsActivity::class.java)) }
        }
        header.addView(heading, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(settings, LinearLayout.LayoutParams(dp(48), dp(48)))
        content.addView(header)

        val hero = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                if (dark) intArrayOf(Color.rgb(49, 67, 103), Color.rgb(27, 39, 61))
                else intArrayOf(Color.rgb(213, 226, 255), Color.rgb(242, 247, 255))
            ).apply { cornerRadius = dp(28).toFloat() }
            setPadding(dp(16), dp(15), dp(16), dp(15)); elevation = dp(2).toFloat()
        }
        hero.addView(TextClock(this).apply {
            format12Hour = "h:mm"; format24Hour = "HH:mm"
            textSize = 54f; gravity = Gravity.CENTER; setTypeface(typeface, Typeface.BOLD)
            setTextColor(if (dark) Color.WHITE else Color.rgb(37, 53, 88))
        })
        hero.addView(TextClock(this).apply {
            format12Hour = "EEEE, d MMMM"; format24Hour = "EEEE, d MMMM"
            textSize = 13f; gravity = Gravity.CENTER
            setTextColor(if (dark) Color.rgb(218, 228, 248) else Color.rgb(83, 101, 140))
        })
        content.addView(hero, LinearLayout.LayoutParams(-1, dp(146)).apply {
            topMargin = dp(15); bottomMargin = dp(14)
        })

        widgetContainer = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        content.addView(widgetContainer, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(10) })

        searchBox = EditText(this).apply {
            hint = "Search apps"; textSize = 15f; maxLines = 1; setSingleLine(true)
            setTextColor(ink); setHintTextColor(muted); setPadding(dp(17), 0, dp(17), 0)
            background = ripple(rounded(surface, 18)); elevation = dp(1).toFloat()
            inputType = android.text.InputType.TYPE_CLASS_TEXT
        }
        content.addView(searchBox, LinearLayout.LayoutParams(-1, dp(52)).apply { bottomMargin = dp(15) })

        val shortcuts = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        addShortcut(shortcuts, "Widgets", "▦") { pickWidget() }
        addShortcut(shortcuts, "Wallpaper", "◈") {
            try { startActivity(Intent(Intent.ACTION_SET_WALLPAPER)) }
            catch (_: Exception) { Toast.makeText(this, "Wallpaper option unavailable", Toast.LENGTH_SHORT).show() }
        }
        if (LauncherPrefs.lockShortcut(this)) addShortcut(shortcuts, "Lock", "⏻") { lockScreen() }
        else addShortcut(shortcuts, "Settings", "⚙") { startActivity(Intent(this, SettingsActivity::class.java)) }
        content.addView(shortcuts, LinearLayout.LayoutParams(-1, dp(66)).apply { bottomMargin = dp(8) })

        val favTitle = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        favTitle.addView(label("Quick launch", 17f, ink, true), LinearLayout.LayoutParams(0, dp(38), 1f))
        favTitle.addView(label("Long-press app to pin", 10f, muted))
        content.addView(favTitle)
        favoritesRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER
            background = rounded(surface, 22); setPadding(dp(5), dp(5), dp(5), dp(5))
        }
        favoritesRow.tag = "favorites"
        favoritesRow.setOnDragListener { dockView, event ->
            when (event.action) {
                android.view.DragEvent.ACTION_DRAG_STARTED ->
                    event.clipDescription?.label == "launcher-app" || event.clipDescription?.label == "dock-app"
                android.view.DragEvent.ACTION_DROP -> {
                    val pkg = event.clipData?.getItemAt(0)?.text?.toString().orEmpty()
                    if (allApps.any { it.packageName == pkg }) {
                        if (event.clipDescription?.label == "dock-app") {
                            if (LauncherPrefs.favorites(this).isEmpty()) {
                                allApps.take(5).forEach { LauncherPrefs.setFavorite(this, it.packageName, true) }
                            }
                            val dockGroup = dockView as ViewGroup
                            val target = (0 until dockGroup.childCount).map { dockGroup.getChildAt(it) }
                                .firstOrNull { event.x >= it.left && event.x <= it.right }
                                ?.tag as? String
                            LauncherPrefs.moveFavorite(this, pkg, target)
                        } else {
                            LauncherPrefs.setFavorite(this, pkg, true)
                        }
                        renderFavorites(LauncherPrefs.favorites(this))
                        Toast.makeText(this, if (event.clipDescription?.label == "dock-app") "Dock order updated" else "Quick Launch mein add ho gaya", Toast.LENGTH_SHORT).show()
                    }
                    true
                }
                android.view.DragEvent.ACTION_DRAG_ENDED -> true
                else -> true
            }
        }
        // The dock is attached below the scrolling app area so it stays visible.

        val section = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        sectionTitle = label("All apps", 20f, ink, true)
        countText = label("", 11f, muted)
        pageIndicator = label("1/1", 11f, muted, true).apply { gravity = Gravity.CENTER; setPadding(dp(8), 0, dp(8), 0) }
        val previousPage = label("‹", 25f, accent, true).apply {
            gravity = Gravity.CENTER; setPadding(dp(8), 0, dp(8), 0)
            setOnClickListener { if (pageIndex > 0) { pageIndex--; renderApps(searchBox.text.toString()) } }
        }
        val nextPage = label("›", 25f, accent, true).apply {
            gravity = Gravity.CENTER; setPadding(dp(8), 0, dp(8), 0)
            setOnClickListener { pageIndex++; renderApps(searchBox.text.toString()) }
        }
        modeButton = label("Folders", 12f, accent, true).apply {
            setPadding(dp(12), dp(8), 0, dp(8))
            setOnClickListener { showFolders() }
        }
        section.addView(sectionTitle, LinearLayout.LayoutParams(0, dp(42), 1f))
        section.addView(countText)
        section.addView(previousPage)
        section.addView(pageIndicator)
        section.addView(nextPage)
        section.addView(modeButton)
        content.addView(section)

        appsGrid = GridLayout(this).apply {
            columnCount = LauncherPrefs.columns(this@MainActivity)
            alignmentMode = GridLayout.ALIGN_BOUNDS; useDefaultMargins = false
            setOnDragListener { grid, event ->
                when (event.action) {
                    android.view.DragEvent.ACTION_DRAG_STARTED ->
                        event.clipDescription?.label == "launcher-app"
                    android.view.DragEvent.ACTION_DROP -> {
                        val dragged = event.clipData?.getItemAt(0)?.text?.toString().orEmpty()
                        val x = event.x.toInt()
                        val y = event.y.toInt()
                        val gridView = grid as GridLayout
                        val target = (0 until gridView.childCount).map { gridView.getChildAt(it) }
                            .firstOrNull { x >= it.left && x <= it.right && y >= it.top && y <= it.bottom }
                            ?.tag as? String
                        if (allApps.any { it.packageName == dragged }) {
                            if (target?.startsWith("folder:") == true) {
                                val folderName = target.removePrefix("folder:")
                                LauncherPrefs.setAppFolder(this@MainActivity, dragged, folderName)
                                Toast.makeText(this@MainActivity, "Moved to " + folderName, Toast.LENGTH_SHORT).show()
                            } else {
                                LauncherPrefs.moveHomeApp(this@MainActivity, dragged, target)
                                Toast.makeText(this@MainActivity, "Home screen order saved", Toast.LENGTH_SHORT).show()
                            }
                            renderApps(searchBox.text.toString())
                        }
                        true
                    }
                    android.view.DragEvent.ACTION_DRAG_ENDED -> true
                    else -> true
                }
            }
        }
        content.addView(appsGrid)
        content.addView(label("MIUI × ONE UI  •  BUILT FOR YOUR PHONE", 9f, muted, true).apply {
            gravity = Gravity.CENTER; letterSpacing = .13f; setPadding(0, dp(24), 0, dp(8))
        })

        scroll.addView(content)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        favoritesRow.minimumHeight = dp(76)
        favoritesRow.elevation = dp(5).toFloat()
        root.addView(favoritesRow, LinearLayout.LayoutParams(-1, dp(78)).apply {
            topMargin = dp(6)
        })
        setContentView(root)

        searchBox.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                showingAll = true; pageIndex = 0; renderApps(s?.toString().orEmpty())
            }
            override fun afterTextChanged(s: android.text.Editable?) = Unit
        })
    }

    private fun addShortcut(parent: LinearLayout, title: String, glyph: String, action: () -> Unit) {
        val item = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            background = ripple(rounded(surface, 18)); isClickable = true; isFocusable = true
            setOnClickListener { action() }
        }
        item.addView(label(glyph, 22f, accent, true).apply { gravity = Gravity.CENTER })
        item.addView(label(title, 10f, muted, true).apply { gravity = Gravity.CENTER; setPadding(0, dp(2), 0, 0) })
        parent.addView(item, LinearLayout.LayoutParams(0, dp(62), 1f).apply {
            setMargins(dp(3), 0, dp(3), 0)
        })
    }

    private fun loadApps() {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        allApps = packageManager.queryIntentActivities(intent, 0).mapNotNull { info ->
            try {
                val pkg = info.activityInfo.packageName
                val activity = info.activityInfo.name
                val fallback = info.loadIcon(packageManager)
                val icon = IconPackManager.iconFor(this, LauncherPrefs.iconPack(this), pkg, activity, fallback)
                AppEntry(info.loadLabel(packageManager).toString(), pkg, icon, activity)
            } catch (_: Exception) { null }
        }.distinctBy { it.packageName }.sortedBy { it.label.lowercase() }
        renderApps("")
    }

    private fun renderApps(query: String) {
        if (!::appsGrid.isInitialized) return
        appsGrid.removeAllViews()
        appsGrid.columnCount = LauncherPrefs.columns(this)
        sectionTitle.text = if (showingAll) "All apps" else "Your apps"
        modeButton.text = "Folders"
        val hidden = LauncherPrefs.hiddenApps(this)
        val folders = LauncherPrefs.appFolders(this)
        val favorites = LauncherPrefs.favorites(this)
        val baseOrder = if (LauncherPrefs.sortOrder(this) == "name") allApps else allApps.sortedBy { it.packageName }
        val savedOrder = LauncherPrefs.homeOrder(this)
        val sorted = if (savedOrder.isEmpty()) baseOrder else baseOrder.withIndex()
            .sortedWith(compareBy<IndexedValue<AppEntry>>(
                { savedOrder.indexOf(it.value.packageName).let { pos -> if (pos < 0) Int.MAX_VALUE else pos } },
                { it.index }
            )).map { it.value }
        val filtered = sorted.filter {
            it.packageName !in hidden && it.packageName !in folders ||
                (it.packageName !in hidden && query.isNotBlank() && (it.label.contains(query, true) || it.packageName.contains(query, true)))
        }.filter { query.isBlank() || it.label.contains(query, true) || it.packageName.contains(query, true) }
        val folderTiles = if (query.isBlank()) folders.values.filter { it.isNotBlank() }.distinct().sorted()
            .filter { folder -> allApps.any { it.packageName !in hidden && folders[it.packageName] == folder } }
            else emptyList()
        val totalItems = folderTiles.size + filtered.size
        countText.text = totalItems.toString() + " items"
        renderFavorites(favorites)
        val pageSize = (LauncherPrefs.columns(this) * LauncherPrefs.rows(this)).coerceAtLeast(1)
        val pageCount = maxOf(1, (totalItems + pageSize - 1) / pageSize)
        pageIndex = pageIndex.coerceIn(0, pageCount - 1)
        pageIndicator.text = "${pageIndex + 1}/$pageCount"
        if (totalItems == 0) {
            appsGrid.addView(label("No apps found", 14f, muted).apply { gravity = Gravity.CENTER; setPadding(0, dp(30), 0, dp(30)) },
                GridLayout.LayoutParams().apply { width = -1; height = -2; columnSpec = GridLayout.spec(0, appsGrid.columnCount) })
            return
        }
        val start = pageIndex * pageSize
        val end = minOf(totalItems, start + pageSize)
        for (position in start until end) {
            if (position < folderTiles.size) addFolderTile(folderTiles[position])
            else addAppTile(filtered[position - folderTiles.size], position - start)
        }
    }

    private fun addFolderTile(folder: String) {
        val mapping = LauncherPrefs.appFolders(this)
        val members = allApps.filter { it.packageName !in LauncherPrefs.hiddenApps(this) && mapping[it.packageName] == folder }
        val tile = LinearLayout(this).apply {
            tag = "folder:" + folder
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(3), dp(9), dp(3), dp(9))
            isClickable = true; isFocusable = true
            background = ripple(rounded(Color.TRANSPARENT, 18))
            contentDescription = folder + " folder, " + members.size + " apps"
            setOnClickListener { openFolder(folder) }
            setOnLongClickListener { renameFolder(folder); true }
        }
        tile.addView(label("▦", 38f, accent, true).apply { gravity = Gravity.CENTER },
            LinearLayout.LayoutParams(dp(52), dp(52)))
        tile.addView(label(folder, 11f, ink, true).apply {
            gravity = Gravity.CENTER; maxLines = 2
            ellipsize = android.text.TextUtils.TruncateAt.END
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })
        tile.addView(label(members.size.toString() + " apps", 9f, muted).apply { gravity = Gravity.CENTER })
        appsGrid.addView(tile, GridLayout.LayoutParams().apply {
            width = 0; height = -2; columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f)
            setMargins(dp(2), dp(2), dp(2), dp(2))
        })
    }

    private fun renderFavorites(favorites: Set<String>) {
        val row = favoritesRow
        row.removeAllViews()
        val pinned = LauncherPrefs.favoriteOrder(this).filter { pkg -> favorites.contains(pkg) }
            .mapNotNull { pkg -> allApps.find { it.packageName == pkg } }.take(5)
        val shown = if (pinned.isEmpty()) allApps.take(5) else pinned
        shown.forEach { app ->
            val tile = LinearLayout(this).apply {
                tag = app.packageName
                orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
                background = ripple(rounded(Color.TRANSPARENT, 16))
                setOnClickListener { launch(app) }
                setOnLongClickListener {
                    val clip = android.content.ClipData.newPlainText("dock-app", app.packageName)
                    startDragAndDrop(clip, View.DragShadowBuilder(this), null, 0)
                    true
                }
            }
            tile.addView(iconWithBadge(app, dp(37)), LinearLayout.LayoutParams(dp(45), dp(43)))
            tile.addView(label(app.label, 9f, muted).apply {
                gravity = Gravity.CENTER; maxLines = 1; ellipsize = android.text.TextUtils.TruncateAt.END
            }, LinearLayout.LayoutParams(-1, -2))
            row.addView(tile, LinearLayout.LayoutParams(0, -1, 1f))
        }
        if (shown.isEmpty()) row.addView(label("No apps available", 12f, muted))
    }

    private fun iconWithBadge(app: AppEntry, size: Int): FrameLayout {
        val frame = FrameLayout(this)
        val icon = ImageView(this).apply {
            setImageDrawable(app.icon); scaleType = ImageView.ScaleType.FIT_CENTER
            shapeIcon(this, size)
        }
        frame.addView(icon, FrameLayout.LayoutParams(size, size, Gravity.CENTER))
        val count = LauncherPrefs.notificationCount(this, app.packageName)
        if (LauncherPrefs.showNotificationBadges(this) && count > 0) {
            val badge = TextView(this).apply {
                text = if (count > 99) "99+" else count.toString()
                textSize = 9f; setTextColor(Color.WHITE); gravity = Gravity.CENTER
                setPadding(dp(4), 0, dp(4), 0); minWidth = dp(17); minHeight = dp(17)
                background = GradientDrawable().apply {
                    setColor(Color.rgb(225, 54, 72)); cornerRadius = dp(12).toFloat()
                    setStroke(dp(1), surface)
                }
            }
            frame.addView(badge, FrameLayout.LayoutParams(-2, dp(18), Gravity.TOP or Gravity.END))
        }
        return frame
    }

    private fun addAppTile(app: AppEntry, index: Int) {
        val tile = LinearLayout(this).apply {
            tag = app.packageName
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setPadding(dp(3), dp(9), dp(3), dp(9)); isClickable = true; isFocusable = true
            contentDescription = app.label; background = ripple(rounded(Color.TRANSPARENT, 18))
            setOnClickListener { launch(app) }
            setOnLongClickListener {
                if (LauncherPrefs.showLabels(this@MainActivity)) {
                    val clip = android.content.ClipData.newPlainText("launcher-app", app.packageName)
                    startDragAndDrop(clip, View.DragShadowBuilder(this), null, 0)
                } else {
                    appActions(app)
                }
                true
            }
        }
        val size = dp(LauncherPrefs.iconSize(this))
        tile.addView(iconWithBadge(app, size), LinearLayout.LayoutParams(size + dp(8), size + dp(8)))
        if (LauncherPrefs.showLabels(this)) {
            val nameRow = LinearLayout(this).apply { gravity = Gravity.CENTER }
            nameRow.addView(label(app.label, 11f, ink).apply {
                maxLines = 2; gravity = Gravity.CENTER; ellipsize = android.text.TextUtils.TruncateAt.END
            }, LinearLayout.LayoutParams(0, -2, 1f))
            nameRow.addView(label("⋮", 16f, muted, true).apply {
                gravity = Gravity.CENTER; setPadding(dp(2), 0, dp(2), 0)
                setOnClickListener { appActions(app) }
            }, LinearLayout.LayoutParams(dp(20), -2))
            tile.addView(nameRow, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
        }
        appsGrid.addView(tile, GridLayout.LayoutParams().apply {
            width = 0; height = -2; columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f)
            setMargins(dp(2), dp(2), dp(2), dp(2))
        })
        val duration = LauncherPrefs.animationDuration(this).toLong()
        if (duration > 0L) {
            tile.alpha = 0f; tile.translationY = dp(7).toFloat()
            tile.animate().alpha(1f).translationY(0f).setStartDelay(index.coerceAtMost(12) * 14L)
                .setDuration(duration).setInterpolator(DecelerateInterpolator()).start()
        }
    }

    private fun launch(app: AppEntry) {
        val intent = packageManager.getLaunchIntentForPackage(app.packageName)
        if (intent != null) try { startActivity(intent) } catch (_: Exception) {
            Toast.makeText(this, "App open nahi ho paya", Toast.LENGTH_SHORT).show()
        }
    }

    private fun appActions(app: AppEntry) {
        val pinned = app.packageName in LauncherPrefs.favorites(this)
        val hidden = app.packageName in LauncherPrefs.hiddenApps(this)
        val currentFolder = LauncherPrefs.appFolders(this)[app.packageName]
        val folderAction = if (currentFolder.isNullOrBlank()) "Add to folder" else "Remove from folder"
        val options = listOf(if (pinned) "Unpin from quick launch" else "Pin to quick launch",
            folderAction, if (hidden) "Show app" else "Hide app", "App info", "Uninstall app")
        AlertDialog.Builder(this).setTitle(app.label).setItems(options.toTypedArray()) { _, which ->
            when (which) {
                0 -> LauncherPrefs.setFavorite(this, app.packageName, !pinned)
                1 -> if (currentFolder.isNullOrBlank()) chooseFolder(app) else LauncherPrefs.setAppFolder(this, app.packageName, null)
                2 -> LauncherPrefs.setHidden(this, app.packageName, !hidden)
                3 -> try { startActivity(Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                    .setData(android.net.Uri.parse("package:${app.packageName}"))) } catch (_: Exception) { }
                4 -> try { startActivity(Intent(Intent.ACTION_DELETE)
                    .setData(android.net.Uri.parse("package:${app.packageName}"))) } catch (_: Exception) {
                    Toast.makeText(this, "Uninstall option unavailable", Toast.LENGTH_SHORT).show()
                }
            }
            renderApps(searchBox.text.toString())
        }.show()
    }

    private fun chooseFolder(app: AppEntry) {
        val existing = LauncherPrefs.folderNames(this)
        AlertDialog.Builder(this).setTitle("Add to folder")
            .setItems((existing + "＋ Create new folder").toTypedArray()) { _, which ->
                if (which == existing.size) {
                    val field = EditText(this).apply { hint = "Folder name"; setSingleLine(true) }
                    AlertDialog.Builder(this).setTitle("New folder").setView(field)
                        .setNegativeButton("Cancel", null).setPositiveButton("Create") { _, _ ->
                            val name = field.text.toString().trim()
                            if (name.isNotEmpty()) LauncherPrefs.setAppFolder(this, app.packageName, name)
                            renderApps("")
                        }.show()
                } else {
                    LauncherPrefs.setAppFolder(this, app.packageName, existing[which]); renderApps("")
                }
            }.setNegativeButton("Cancel", null).show()
    }

    private fun openFolder(name: String) {
        val mapping = LauncherPrefs.appFolders(this)
        val members = allApps.filter { it.packageName !in LauncherPrefs.hiddenApps(this) && mapping[it.packageName] == name }
        AlertDialog.Builder(this).setTitle(name + " (" + members.size + ")")
            .setItems(members.map { it.label }.toTypedArray()) { _, index -> members.getOrNull(index)?.let { launch(it) } }
            .setNeutralButton("Rename") { _, _ -> renameFolder(name) }
            .setNegativeButton("Close", null).show()
    }

    private fun renameFolder(name: String) {
        val members = allApps.filter { LauncherPrefs.appFolders(this)[it.packageName] == name }
        val field = EditText(this).apply { setText(name); setSingleLine(true) }
        AlertDialog.Builder(this).setTitle("Rename folder").setView(field)
            .setPositiveButton("Save") { _, _ ->
                val next = field.text.toString().trim()
                if (next.isNotEmpty() && next != name) {
                    members.forEach { LauncherPrefs.setAppFolder(this, it.packageName, next) }
                    renderApps(searchBox.text.toString())
                }
            }.setNegativeButton("Cancel", null).show()
    }

    private fun showFolders() {
        val names = LauncherPrefs.folderNames(this)
        if (names.isEmpty()) {
            Toast.makeText(this, "Long-press an app and choose Add to folder", Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this).setTitle("Your folders").setItems(names.toTypedArray()) { _, which ->
            openFolder(names[which])
        }.setNegativeButton("Close", null).show()
    }

    private fun pickWidget() {
        val id = widgetHost.allocateAppWidgetId()
        pendingWidgetId = id
        val pick = Intent(AppWidgetManager.ACTION_APPWIDGET_PICK)
            .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id)
        try { startActivityForResult(pick, REQUEST_WIDGET) }
        catch (_: Exception) {
            widgetHost.deleteAppWidgetId(id)
            pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
            Toast.makeText(this, "Widget picker unavailable", Toast.LENGTH_SHORT).show()
        }
    }

    private fun completeWidgetSetup(id: Int) {
        val info = widgetManager.getAppWidgetInfo(id)
        if (info == null) {
            widgetHost.deleteAppWidgetId(id)
            Toast.makeText(this, "Widget provider unavailable", Toast.LENGTH_SHORT).show()
            return
        }
        if (info.configure != null) {
            val configure = Intent(AppWidgetManager.ACTION_APPWIDGET_CONFIGURE)
                .setComponent(info.configure)
                .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id)
            try { startActivityForResult(configure, REQUEST_WIDGET_CONFIGURE) }
            catch (_: Exception) {
                widgetHost.deleteAppWidgetId(id)
                pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
            }
        } else saveWidget(id)
    }

    private fun saveWidget(id: Int) {
        LauncherPrefs.setWidgetIds(this, LauncherPrefs.widgetIds(this) + id)
        pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
        renderWidgets()
        Toast.makeText(this, "Widget added to home screen", Toast.LENGTH_SHORT).show()
    }

    private fun renderWidgets() {
        if (!::widgetContainer.isInitialized) return
        widgetContainer.removeAllViews()
        val validIds = mutableListOf<Int>()
        LauncherPrefs.widgetIds(this).distinct().forEach { id ->
            val info = widgetManager.getAppWidgetInfo(id)
            if (info == null) {
                widgetHost.deleteAppWidgetId(id)
            } else {
                try {
                    val hostView = widgetHost.createView(this, id, info)
                    hostView.setAppWidget(id, info)
                    val card = LinearLayout(this).apply {
                        orientation = LinearLayout.VERTICAL
                        background = rounded(surface, 20)
                        setPadding(dp(8), dp(6), dp(8), dp(6))
                    }
                    val header = LinearLayout(this).apply {
                        orientation = LinearLayout.HORIZONTAL
                        gravity = Gravity.CENTER_VERTICAL
                    }
                    header.addView(label(info.loadLabel(packageManager).toString(), 12f, muted, true),
                        LinearLayout.LayoutParams(0, dp(30), 1f))
                    header.addView(label("Remove", 11f, accent, true).apply {
                        setPadding(dp(10), dp(6), dp(4), dp(6))
                        setOnClickListener {
                            LauncherPrefs.setWidgetIds(this@MainActivity,
                                LauncherPrefs.widgetIds(this@MainActivity).filterNot { it == id })
                            widgetHost.deleteAppWidgetId(id)
                            renderWidgets()
                        }
                    })
                    card.addView(header)
                    card.addView(hostView, LinearLayout.LayoutParams(-1, -2))
                    widgetContainer.addView(card, LinearLayout.LayoutParams(-1, -2).apply {
                        bottomMargin = dp(8)
                    })
                    validIds.add(id)
                } catch (_: Exception) {
                    // A faulty third-party widget must not crash the launcher or leak its allocated ID.
                    widgetHost.deleteAppWidgetId(id)
                }
            }
        }
        if (validIds.size != LauncherPrefs.widgetIds(this).distinct().size) {
            LauncherPrefs.setWidgetIds(this, validIds)
        }
    }

    @Deprecated("Legacy widget picker callback remains supported by Android")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        val returnedId = data?.getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, AppWidgetManager.INVALID_APPWIDGET_ID)
            ?: AppWidgetManager.INVALID_APPWIDGET_ID
        val id = if (returnedId >= 0) returnedId else pendingWidgetId
        when (requestCode) {
            REQUEST_WIDGET -> if (resultCode == RESULT_OK && id >= 0) completeWidgetSetup(id)
                else if (id >= 0) {
                    widgetHost.deleteAppWidgetId(id)
                    pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
                }
            REQUEST_WIDGET_CONFIGURE -> if (resultCode == RESULT_OK && id >= 0) saveWidget(id)
                else if (id >= 0) {
                    widgetHost.deleteAppWidgetId(id)
                    pendingWidgetId = AppWidgetManager.INVALID_APPWIDGET_ID
                }
        }
    }

    companion object {
        private const val REQUEST_WIDGET = 712
        private const val REQUEST_WIDGET_CONFIGURE = 713
    }
}
