package com.rvkss.miuioneui

import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification

class LauncherNotificationListener : NotificationListenerService() {
    override fun onNotificationPosted(sbn: StatusBarNotification) = refreshCounts()
    override fun onNotificationRemoved(sbn: StatusBarNotification) = refreshCounts()
    private fun refreshCounts() {
        try {
            val counts = activeNotifications.orEmpty()
                .filterNot { (it.notification.flags and android.app.Notification.FLAG_GROUP_SUMMARY) != 0 }
                .groupingBy { it.packageName }.eachCount()
            val editor = getSharedPreferences("notification_badges", MODE_PRIVATE).edit().clear()
            counts.forEach { (pkg, count) -> editor.putInt(pkg, count) }
            editor.apply()
            sendBroadcast(android.content.Intent(ACTION_BADGES_UPDATED).setPackage(packageName))
        } catch (_: Exception) { }
    }
    override fun onListenerConnected() { super.onListenerConnected(); refreshCounts() }
    companion object { const val ACTION_BADGES_UPDATED = "com.rvkss.miuioneui.BADGES_UPDATED" }
}
