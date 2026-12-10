package com.rvkss.miuioneui

import android.content.Context
import org.json.JSONObject

object LauncherPrefs {
    private const val FILE = "launcher_preferences"
    private fun p(c: Context) = c.getSharedPreferences(FILE, Context.MODE_PRIVATE)
    fun notificationCount(c: Context, pkg: String): Int = c.getSharedPreferences("notification_badges", Context.MODE_PRIVATE).getInt(pkg, 0).coerceAtLeast(0)
    fun showNotificationBadges(c: Context) = p(c).getBoolean("show_notification_badges", true)
    fun setShowNotificationBadges(c: Context, enabled: Boolean) = p(c).edit().putBoolean("show_notification_badges", enabled).apply()
    fun iconPack(c: Context) = p(c).getString("icon_pack", "").orEmpty()
    fun setIconPack(c: Context, packageName: String) = p(c).edit().putString("icon_pack", packageName).apply()
    fun columns(c: Context) = p(c).getInt("columns", 4).coerceIn(3, 6)
    fun rows(c: Context) = p(c).getInt("rows", 4).coerceIn(3, 7)
    fun iconSize(c: Context) = p(c).getInt("icon_size", 50).coerceIn(40, 72)
    fun showLabels(c: Context) = p(c).getBoolean("show_labels", true)
    fun darkMode(c: Context) = p(c).getBoolean("dark_mode", false)
    fun sortOrder(c: Context) = p(c).getString("sort_order", "name") ?: "name"
    fun animationDuration(c: Context) = p(c).getInt("animation_duration", 190).coerceIn(0, 400)
    fun rootGestures(c: Context) = p(c).getBoolean("root_gestures", true)
    fun rootSwipeAnywhere(c: Context) = p(c).getBoolean("root_swipe_anywhere", false)
    fun lockShortcut(c: Context) = p(c).getBoolean("lock_shortcut", true)
    fun setLockShortcut(c: Context, enabled: Boolean) = p(c).edit().putBoolean("lock_shortcut", enabled).apply()
    fun setRootSwipeAnywhere(c: Context, enabled: Boolean) = p(c).edit().putBoolean("root_swipe_anywhere", enabled).apply()
    fun iconShape(c: Context) = p(c).getString("icon_shape", "rounded") ?: "rounded"
    fun accentColor(c: Context) = p(c).getString("accent_color", "blue") ?: "blue"
    fun setAccentColor(c: Context, value: String) = p(c).edit().putString("accent_color", value).apply()
    fun setIconShape(c: Context, value: String) = p(c).edit().putString("icon_shape", value).apply()
    fun setRootGestures(c: Context, enabled: Boolean) = p(c).edit().putBoolean("root_gestures", enabled).apply()
    fun setAnimationDuration(c: Context, v: Int) = p(c).edit().putInt("animation_duration", v.coerceIn(0, 400)).apply()

    fun appFolders(c: Context): Map<String, String> {
        return try {
            val json = JSONObject(p(c).getString("app_folders", "{}") ?: "{}")
            buildMap {
                val keys = json.keys()
                while (keys.hasNext()) { val key = keys.next(); put(key, json.optString(key)) }
            }
        } catch (_: Exception) { emptyMap() }
    }
    fun folderNames(c: Context) = appFolders(c).values.filter { it.isNotBlank() }.distinct().sorted()
    fun setAppFolder(c: Context, packageName: String, folder: String?) {
        val values = appFolders(c).toMutableMap()
        if (folder.isNullOrBlank()) values.remove(packageName) else values[packageName] = folder
        val json = JSONObject()
        values.forEach { (k, v) -> json.put(k, v) }
        p(c).edit().putString("app_folders", json.toString()).apply()
    }
    fun favorites(c: Context): Set<String> = p(c).getStringSet("favorites", emptySet())?.toSet() ?: emptySet()
    fun favoriteOrder(c: Context): List<String> {
        val saved = p(c).getString("favorite_order", "").orEmpty().split(",").filter { it.isNotBlank() }
        return (saved + favorites(c).filterNot { it in saved }.sorted()).distinct()
    }
    fun setFavorite(c: Context, pkg: String, enabled: Boolean) {
        val values = favorites(c).toMutableSet()
        val order = favoriteOrder(c).toMutableList()
        if (enabled) {
            values.add(pkg)
            if (pkg !in order) order.add(pkg)
        } else {
            values.remove(pkg)
            order.remove(pkg)
        }
        p(c).edit().putStringSet("favorites", values).putString("favorite_order", order.joinToString(",")).apply()
    }
    fun moveFavoriteToEnd(c: Context, pkg: String) = moveFavorite(c, pkg, null)

    fun moveFavorite(c: Context, pkg: String, targetPackage: String?) {
        if (pkg !in favorites(c) || pkg == targetPackage) return
        val order = favoriteOrder(c).toMutableList()
        order.remove(pkg)
        val targetIndex = targetPackage?.let { order.indexOf(it) } ?: -1
        if (targetIndex >= 0) order.add(targetIndex, pkg) else order.add(pkg)
        p(c).edit().putString("favorite_order", order.joinToString(",")).apply()
    }
    fun homeOrder(c: Context): List<String> =
        p(c).getString("home_order", "").orEmpty().split(",").filter { it.isNotBlank() }

    fun setHomeOrder(c: Context, order: List<String>) {
        p(c).edit().putString("home_order", order.distinct().joinToString(",")).apply()
    }

    fun moveHomeApp(c: Context, packageName: String, targetPackage: String?) {
        val order = homeOrder(c).toMutableList()
        order.remove(packageName)
        if (targetPackage == null) order.add(packageName)
        else {
            val targetIndex = order.indexOf(targetPackage)
            if (targetIndex < 0) order.add(packageName) else order.add(targetIndex, packageName)
        }
        setHomeOrder(c, order)
    }

    fun hiddenApps(c: Context): Set<String> = p(c).getStringSet("hidden_apps", emptySet())?.toSet() ?: emptySet()
    fun setHidden(c: Context, pkg: String, hidden: Boolean) {
        val values = hiddenApps(c).toMutableSet()
        if (hidden) values.add(pkg) else values.remove(pkg)
        p(c).edit().putStringSet("hidden_apps", values).apply()
    }
    fun setColumns(c: Context, v: Int) = p(c).edit().putInt("columns", v.coerceIn(3, 6)).apply()
    fun setRows(c: Context, v: Int) = p(c).edit().putInt("rows", v.coerceIn(3, 7)).apply()
    fun setIconSize(c: Context, v: Int) = p(c).edit().putInt("icon_size", v.coerceIn(40, 72)).apply()
    fun setShowLabels(c: Context, v: Boolean) = p(c).edit().putBoolean("show_labels", v).apply()
    fun setDarkMode(c: Context, v: Boolean) = p(c).edit().putBoolean("dark_mode", v).apply()
    fun setSortOrder(c: Context, v: String) = p(c).edit().putString("sort_order", if (v == "name") "name" else "package").apply()
    fun widgetIds(c: Context): List<Int> = p(c).getString("widget_ids", "")!!.split(",").mapNotNull { it.toIntOrNull() }
    fun setWidgetIds(c: Context, ids: List<Int>) = p(c).edit().putString("widget_ids", ids.distinct().joinToString(",")).apply()
}
