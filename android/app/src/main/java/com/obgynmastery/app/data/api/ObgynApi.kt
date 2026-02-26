package com.obgynmastery.app.data.api

import com.obgynmastery.app.data.model.Question
import retrofit2.Response
import retrofit2.http.GET
import retrofit2.http.PATCH
import retrofit2.http.Path
import retrofit2.http.Query

interface ObgynApi {

    @GET("questions/next")
    suspend fun getNextQuestion(
        @Query("current_global_id") currentGlobalId: Int
    ): Response<Question>

    @GET("questions/previous")
    suspend fun getPreviousQuestion(
        @Query("current_global_id") currentGlobalId: Int
    ): Response<Question>

    @GET("questions/{global_id}")
    suspend fun getQuestion(
        @Path("global_id") globalId: Int
    ): Response<Question>

    @PATCH("questions/{global_id}/answer")
    suspend fun submitAnswer(
        @Path("global_id") globalId: Int,
        @Query("is_correct") isCorrect: Boolean
    ): Response<Map<String, Any>>

    @GET("questions/{global_id}/answer")
    suspend fun checkAnswer(
        @Path("global_id") globalId: Int
    ): Response<Map<String, Any>>
}
