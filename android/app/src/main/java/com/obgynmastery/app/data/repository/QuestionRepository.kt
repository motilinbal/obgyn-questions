package com.obgynmastery.app.data.repository

import com.obgynmastery.app.data.api.ApiClient
import com.obgynmastery.app.data.model.Question
import com.obgynmastery.app.data.model.QuestionResponse
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class QuestionRepository {

    private val api = ApiClient.api

    suspend fun getNextQuestion(currentGlobalId: Int): QuestionResponse = withContext(Dispatchers.IO) {
        try {
            val response = api.getNextQuestion(currentGlobalId)
            if (response.isSuccessful) {
                response.body()?.let { question ->
                    QuestionResponse.Success(question)
                } ?: QuestionResponse.Error("Empty response")
            } else {
                // Check if it's a completion response (status field)
                val errorBody = response.errorBody()?.string()
                if (errorBody?.contains("COMPLETED") == true) {
                    QuestionResponse.Completed("All questions mastered!")
                } else {
                    QuestionResponse.Error("Error: ${response.code()}")
                }
            }
        } catch (e: Exception) {
            QuestionResponse.Error(e.message ?: "Unknown error")
        }
    }

    suspend fun getPreviousQuestion(currentGlobalId: Int): QuestionResponse = withContext(Dispatchers.IO) {
        try {
            val response = api.getPreviousQuestion(currentGlobalId)
            if (response.isSuccessful) {
                response.body()?.let { question ->
                    QuestionResponse.Success(question)
                } ?: QuestionResponse.Error("Empty response")
            } else {
                QuestionResponse.Error("Error: ${response.code()}")
            }
        } catch (e: Exception) {
            QuestionResponse.Error(e.message ?: "Unknown error")
        }
    }

    suspend fun getQuestion(globalId: Int): QuestionResponse = withContext(Dispatchers.IO) {
        try {
            val response = api.getQuestion(globalId)
            if (response.isSuccessful) {
                response.body()?.let { question ->
                    QuestionResponse.Success(question)
                } ?: QuestionResponse.Error("Empty response")
            } else {
                QuestionResponse.Error("Error: ${response.code()}")
            }
        } catch (e: Exception) {
            QuestionResponse.Error(e.message ?: "Unknown error")
        }
    }

    suspend fun submitAnswer(globalId: Int, isCorrect: Boolean): Boolean = withContext(Dispatchers.IO) {
        try {
            val response = api.submitAnswer(globalId, isCorrect)
            response.isSuccessful
        } catch (e: Exception) {
            false
        }
    }
}
