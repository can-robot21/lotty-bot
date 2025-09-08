package com.example.robotnav.net

import com.squareup.moshi.JsonClass
import retrofit2.http.*
import retrofit2.Retrofit
import retrofit2.converter.moshi.MoshiConverterFactory

interface RobotApi {
    @POST("/api/v1/robots/{id}/status")
    suspend fun uploadStatus(@Path("id") id: String, @Body body: StatusReq): Unit

    @POST("/api/v1/robots/{id}/paths")
    suspend fun addPath(@Path("id") id: String, @Body body: PathReq): Unit

    @POST("/api/v1/robots/{id}/commands")
    suspend fun sendCommand(@Path("id") id: String, @Body body: CommandReq): Unit

    @GET("/api/v1/robots/{id}/camera/stream_url")
    suspend fun streamUrl(@Path("id") id: String): StreamUrlRes
}

@JsonClass(generateAdapter = true)
data class StatusReq(val battery: Int, val x: Double, val y: Double, val theta: Double)
@JsonClass(generateAdapter = true)
data class PathReq(val waypoints: List<List<Double>>)
@JsonClass(generateAdapter = true)
data class CommandReq(val cmd: String, val args: Map<String, Any?> = emptyMap())
@JsonClass(generateAdapter = true)
data class StreamUrlRes(val url: String)

object ApiFactory {
    fun create(baseUrl: String): RobotApi =
        Retrofit.Builder()
            .baseUrl(baseUrl)
            .addConverterFactory(MoshiConverterFactory.create())
            .build()
            .create(RobotApi::class.java)
}