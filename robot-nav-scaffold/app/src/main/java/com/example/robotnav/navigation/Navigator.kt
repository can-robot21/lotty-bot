package com.example.robotnav.navigation

import com.example.robotnav.model.*
import com.example.robotnav.planning.GlobalPlanner
import com.example.robotnav.planning.LocalPlanner
import com.example.robotnav.repository.MapRepository
import timber.log.Timber

class Navigator(
    private val planner: GlobalPlanner,
    private val local: LocalPlanner,
    private val mapRepo: MapRepository,
    private val cmdOut: (Command)->Unit
) {
    private var currentPath: Path = Path(emptyList())
    private var goal: Waypoint? = null

    fun startAuto(goal: Waypoint) {
        this.goal = goal
        val grid = mapRepo.currentGrid() ?: return
        // TODO: replace Pose(0,0,0) with real localization
        currentPath = planner.plan(grid, Pose2D(0.0,0.0,0.0), Pose2D(goal.x, goal.y, 0.0))
        Timber.d("Planned ${currentPath.waypoints.size} waypoints")
    }

    fun tick(state: RobotState) {
        val g = goal ?: return
        val grid = mapRepo.currentGrid() ?: return
        if (distance(state.pose, Pose2D(g.x, g.y, 0.0)) < 0.2) {
            cmdOut(Command.Stop)
            Timber.d("Goal reached")
            goal = null
            return
        }
        if (currentPath.waypoints.isEmpty()) return
        val cmd = local.nextCommand(state, currentPath, grid)
        cmdOut(cmd)
    }
}