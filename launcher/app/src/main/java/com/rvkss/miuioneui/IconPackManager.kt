package com.rvkss.miuioneui

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Resources
import android.graphics.drawable.Drawable
import org.xmlpull.v1.XmlPullParser

object IconPackManager {
    data class IconPack(val packageName: String, val label: String)

    private val themeActions = listOf(
        "org.adw.launcher.THEMES",
        "com.novalauncher.THEME",
        "com.anddoes.launcher.THEME",
        "com.teslacoilsw.launcher.THEME",
        "com.gau.go.launcherex.theme",
        "com.dlto.atom.launcher.THEME",
        "com.tsf.shell.themes",
        "com.fede.launcher.THEME"
    )
    private val iconMapCache = mutableMapOf<String, Map<String, String>>()

    fun installedPacks(context: Context): List<IconPack> {
        val pm = context.packageManager
        val packs = linkedMapOf<String, IconPack>()
        themeActions.forEach { action ->
            try {
                pm.queryIntentActivities(Intent(action), PackageManager.MATCH_DEFAULT_ONLY).forEach { info ->
                    val pkg = info.activityInfo.packageName
                    if (pkg != context.packageName && !packs.containsKey(pkg)) {
                        val label = try { info.loadLabel(pm).toString() } catch (_: Exception) { pkg }
                        packs[pkg] = IconPack(pkg, label)
                    }
                }
            } catch (_: Exception) { }
        }
        return packs.values.sortedBy { it.label.lowercase() }
    }

    fun iconFor(context: Context, packPackage: String, appPackage: String, activityName: String, fallback: Drawable): Drawable {
        if (packPackage.isBlank()) return fallback
        return try {
            val resources = context.packageManager.getResourcesForApplication(packPackage)
            val mappings = iconMapCache.getOrPut(packPackage) { readMappings(resources, packPackage) }
            val drawableName = mappings["$appPackage/$activityName"] ?: mappings[appPackage] ?: return fallback
            val drawableId = resources.getIdentifier(drawableName, "drawable", packPackage)
            if (drawableId == 0) fallback else resources.getDrawable(drawableId, context.theme)
        } catch (_: Exception) {
            fallback
        }
    }

    private fun readMappings(resources: Resources, packPackage: String): Map<String, String> {
        val xmlId = resources.getIdentifier("appfilter", "xml", packPackage)
        if (xmlId == 0) return emptyMap()
        val result = linkedMapOf<String, String>()
        val parser = resources.getXml(xmlId)
        try {
            var event = parser.eventType
            while (event != XmlPullParser.END_DOCUMENT) {
                if (event == XmlPullParser.START_TAG && parser.name == "item") {
                    val component = parser.getAttributeValue(null, "component")
                    val drawable = parser.getAttributeValue(null, "drawable")
                    if (!component.isNullOrBlank() && !drawable.isNullOrBlank()) {
                        val raw = component.removePrefix("ComponentInfo{").removeSuffix("}")
                        val parts = raw.split("/", limit = 2)
                        if (parts.size == 2) {
                            val pkg = parts[0]
                            val rawClass = parts[1]
                            val className = if (rawClass.startsWith(".")) pkg + rawClass else rawClass
                            result["$pkg/$className"] = drawable
                            if (!result.containsKey(pkg)) result[pkg] = drawable
                        }
                    }
                }
                event = parser.next()
            }
        } finally {
            parser.close()
        }
        return result
    }
}
