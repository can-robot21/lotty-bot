package com.example.robotnav.service

import android.content.Context
import android.content.Intent
import androidx.core.content.ContextCompat

object ServiceController {
    fun ensureRunning(ctx: Context) {
        val i = Intent(ctx, RobotService::class.java)
        ContextCompat.startForegroundService(ctx, i)
    }
}