package com.example.robotnav.comm.serial

import android.content.Context
import com.example.robotnav.comm.RobotLink
import com.example.robotnav.model.Command
import com.example.robotnav.model.RobotState
import com.example.robotnav.model.Pose2D
import kotlinx.coroutines.delay

class UsbSerialLink(private val ctx: Context): RobotLink {
    override suspend fun connect(): Boolean {
        // TODO: enumerate CH340/CDC and open a port using usb-serial-for-android
        return true
    }
    override suspend fun send(cmd: Command) {
        // TODO: encode to JSON line and write to serial
    }
    override suspend fun readState(): RobotState {
        // TODO: read line, parse JSON to RobotState
        // Temporary fake odom for scaffolding
        delay(30)
        return RobotState(pose = Pose2D(0.0,0.0,0.0), battery = 90)
    }
}