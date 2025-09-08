package com.example.robotnav.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import com.example.robotnav.R
import com.example.robotnav.comm.RobotLink
import com.example.robotnav.comm.serial.UsbSerialLink
import com.example.robotnav.model.*
import com.example.robotnav.navigation.Navigator
import com.example.robotnav.planning.AStarPlanner
import com.example.robotnav.planning.PurePursuit
import com.example.robotnav.repository.InMemoryMapRepository
import kotlinx.coroutines.*
import timber.log.Timber

class RobotService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private lateinit var link: RobotLink
    private lateinit var navigator: Navigator

    override fun onCreate() {
        super.onCreate()
        startForeground(1, notif())
        link = UsbSerialLink(this)
        navigator = Navigator(
            planner = AStarPlanner(),
            local = PurePursuit(),
            mapRepo = InMemoryMapRepository(),
            cmdOut = { cmd -> scope.launch { link.send(cmd) } }
        )
        scope.launch { controlLoop() }
    }

    private suspend fun controlLoop() {
        withContext(Dispatchers.Default) {
            while (isActive) {
                try {
                    val state = link.readState()
                    navigator.tick(state)
                } catch (e: Exception) {
                    Timber.e(e, "controlLoop error")
                    delay(200)
                }
                delay(30)
            }
        }
    }

    private fun notif(): Notification {
        val channelId = "robot_channel"
        val nm = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= 26) {
            val ch = NotificationChannel(channelId, getString(R.string.notif_channel_name),
                NotificationManager.IMPORTANCE_LOW).apply {
                description = getString(R.string.notif_channel_desc)
            }
            nm.createNotificationChannel(ch)
        }
        return NotificationCompat.Builder(this, channelId)
            .setContentTitle("Robot control running")
            .setSmallIcon(R.mipmap.ic_launcher)
            .build()
    }

    override fun onBind(intent: Intent?): IBinder? = null
    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }
}