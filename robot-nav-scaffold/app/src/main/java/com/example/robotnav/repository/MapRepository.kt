package com.example.robotnav.repository

import com.example.robotnav.model.*

interface MapRepository {
    fun currentGrid(): OccupancyGrid?
    fun save(grid: OccupancyGrid)
    fun clear()
}

class InMemoryMapRepository: MapRepository {
    @Volatile private var grid: OccupancyGrid? = OccupancyGrid(
        width = 100, height = 100, resolution = 0.05,
        origin = Pose2D(0.0,0.0,0.0),
        cells = IntArray(100*100){ 0 }
    )
    override fun currentGrid(): OccupancyGrid? = grid
    override fun save(grid: OccupancyGrid) { this.grid = grid }
    override fun clear() { this.grid = null }
}