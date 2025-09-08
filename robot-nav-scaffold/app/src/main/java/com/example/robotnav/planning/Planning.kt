package com.example.robotnav.planning

import com.example.robotnav.model.*
import kotlin.math.*

interface GlobalPlanner {
    fun plan(grid: OccupancyGrid, start: Pose2D, goal: Pose2D): Path
}
interface LocalPlanner {
    fun nextCommand(state: RobotState, path: Path, grid: OccupancyGrid): Command.Drive
}

class AStarPlanner: GlobalPlanner {
    override fun plan(grid: OccupancyGrid, start: Pose2D, goal: Pose2D): Path {
        // Minimal stub: straight-line waypoints (replace with A*)
        val steps = 10
        val dx = (goal.x - start.x)/steps
        val dy = (goal.y - start.y)/steps
        val wps = (1..steps).map { i -> Waypoint(start.x + i*dx, start.y + i*dy) }
        return Path(wps)
    }
}

class PurePursuit(private val lookahead: Double = 0.5,
                  private val vMax: Double = 0.3,
                  private val wMax: Double = 1.0): LocalPlanner {
    override fun nextCommand(state: RobotState, path: Path, grid: OccupancyGrid): Command.Drive {
        val target = findLookahead(state.pose, path, lookahead) ?: return Command.Drive(0.0, 0.0)
        val dx = target.x - state.pose.x
        val dy = target.y - state.pose.y
        val heading = atan2(dy, dx)
        var w = normalizeAngle(heading - state.pose.theta)
        var v = min(vMax, sqrt(dx*dx + dy*dy))
        w = w.coerceIn(-wMax, wMax)
        return Command.Drive(v, w)
    }
    private fun findLookahead(pose: Pose2D, path: Path, L: Double): Waypoint? {
        return path.waypoints.minByOrNull { hypot(it.x - pose.x, it.y - pose.y) }
    }
    private fun normalizeAngle(a: Double): Double {
        var x = a
        while (x > Math.PI) x -= 2*Math.PI
        while (x < -Math.PI) x += 2*Math.PI
        return x
    }
}