package com.obgynmastery.app.data.model

import com.google.gson.annotations.SerializedName

data class Question(
    @SerializedName("global_id")
    val globalId: Int,
    @SerializedName("test_name")
    val testName: String,
    @SerializedName("question_number")
    val questionNumber: Int,
    @SerializedName("question_text")
    val questionText: String,
    val options: List<Option>,
    val explanation: String,
    val seen: Boolean = false,
    @SerializedName("answered_correctly")
    val answeredCorrectly: Boolean = false
)

data class Option(
    val content: String,
    @SerializedName("isCorrect")
    val isCorrect: Boolean
)

data class CompletionResponse(
    val status: String,
    val message: String
)

sealed class QuestionResponse {
    data class Success(val question: Question) : QuestionResponse()
    data class Completed(val message: String) : QuestionResponse()
    data class Error(val error: String) : QuestionResponse()
}
