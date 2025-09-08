package com.example.robotnav.comm

import com.example.robotnav.model.Command
import com.example.robotnav.model.RobotState

interface RobotLink {
    suspend fun connect(): Boolean
    suspend fun send(cmd: Command)
    suspend fun readState(): RobotState
}