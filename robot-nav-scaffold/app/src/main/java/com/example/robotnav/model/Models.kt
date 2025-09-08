package com.example.robotnav.model

import kotlin.math.hypot

data class Pose2D(val x: Double, val y: Double, val theta: Double)
data class Velocity(val linear: Double, val angular: Double)
data class Waypoint(val x: Double, val y: Double, val id: String = java.util.UUID.randomUUID().toString())
data class Path(val waypoints: List<Waypoint>)
data class OccupancyGrid(
    val width: Int, val height: Int, val resolution: Double,
    val origin: Pose2D, val cells: IntArray // -1 unknown, 0 free, 100 occ
)
data class RobotState(val pose: Pose2D, val battery: Int, val stampMs: Long = System.currentTimeMillis())

sealed class Command {
    data class Drive(val v: Double, val w: Double): Command()
    data object Stop: Command()
    data class Servo(val id: Int, val angle: Int): Command()
}

fun distance(a: Pose2D, b: Pose2D): Double = hypot(a.x - b.x, a.y - b.y)