package com.rvkss.miuioneui

import android.content.Context

/** User-selectable launcher preferences. Kept separate from Android system settings. */
object LauncherPrefs {
    private const val FILE = "launcher_preferences"
    private const val KEY_COLUMNS = "columns"
    private const val KEY_ICON_SIZE = "icon_size"
    private const val KEY_LABELS = "show_labels"
    private const val KEY_DARK = "dark_mode"
    private const val KEY_SORT = "sort_order"
    private const val KEY_FOLDERS = "app_folders"

    fun columns(context: Context) = prefs(context).getInt(KEY_COLUMNS, 5).coerceIn(4, 6)
    fun iconSize(context: Context) = prefs(context).getInt(KEY_ICON_SIZE, 52).coerceIn(44, 72)
    fun showLabels(context: Context) = prefs(context).getBoolean(KEY_LABELS, true)
    fun darkMode(context: Context) = prefs(context).getBoolean(KEY_DARK, false)
    fun sortOrder(context: Context) = prefs(context).getString(KEY_SORT, "name") ?: "name"
    fun appFolders(context: Context): Map<String, String> {
        val raw = prefs(context).getString(KEY_FOLDERS, "{}") ?: "{}"
        return try {
            val json = org.json.JSONObject(raw)
            buildMap { val keys = json.keys(); while (keys.hasNext()) { val key = keys.next(); put(key, json.optString(key)) } }
        } catch (_: Exception) { emptyMap() }
    }
    fun folderNames(context: Context) = appFolders(context).values.filter { it.isNotBlank() }.distinct().sorted()
    fun setAppFolder(context: Context, packageName: String, folder: String?) {
        val json = org.json.JSONObject()
        appFolders(context).toMutableMap().apply { if (folder.isNullOrBlank()) remove(packageName) else put(packageName, folder) }.forEach { (key, value) -> json.put(key, value) }
        prefs(context).edit().putString(KEY_FOLDERS, json.toString()).apply()
    }

    fun setColumns(context: Context, value: Int) = prefs(context).edit().putInt(KEY_COLUMNS, value.coerceIn(4, 6)).apply()
    fun setIconSize(context: Context, value: Int) = prefs(context).edit().putInt(KEY_ICON_SIZE, value.coerceIn(44, 72)).apply()
    fun setShowLabels(context: Context, value: Boolean) = prefs(context).edit().putBoolean(KEY_LABELS, value).apply()
    fun setDarkMode(context: Context, value: Boolean) = prefs(context).edit().putBoolean(KEY_DARK, value).apply()
    fun setSortOrder(context: Context, value: String) = prefs(context).edit().putString(KEY_SORT, if (value == "name") "name" else "package").apply()

    private fun prefs(context: Context) = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
}
