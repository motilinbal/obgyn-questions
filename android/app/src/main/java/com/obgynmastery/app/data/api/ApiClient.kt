package com.obgynmastery.app.data.api

import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object ApiClient {

    // Configure this to your server address
    // For emulator: http://10.0.2.2:8001 (Android emulator localhost)
    // For USB debugging: http://127.0.0.1:8001 (with adb reverse tcp:8001 tcp:8001)
    // For production (WireGuard VPN): http://10.100.0.1:8001
    private const val BASE_URL = "http://10.100.0.1:8001/api/"

    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BASIC
    }

    private val okHttpClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()

    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(okHttpClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    val api: ObgynApi = retrofit.create(ObgynApi::class.java)

    fun updateBaseUrl(newUrl: String) {
        // Allow updating URL at runtime for different environments
        val newRetrofit = Retrofit.Builder()
            .baseUrl("$newUrl/api/")
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        // Note: In production, you'd want a better solution
    }
}
