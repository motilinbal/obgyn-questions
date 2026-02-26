package com.obgynmastery.app.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.obgynmastery.app.data.model.Option
import com.obgynmastery.app.data.model.Question
import com.obgynmastery.app.data.model.QuestionResponse
import com.obgynmastery.app.data.repository.QuestionRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class QuestionUiState(
    val currentQuestion: Question? = null,
    val selectedOption: Option? = null,
    val isAnswerSubmitted: Boolean = false,
    val isLoading: Boolean = false,
    val isCompleted: Boolean = false,
    val error: String? = null,
    val currentGlobalId: Int = 0
)

class QuestionViewModel : ViewModel() {

    private val repository = QuestionRepository()

    private val _uiState = MutableStateFlow(QuestionUiState())
    val uiState: StateFlow<QuestionUiState> = _uiState.asStateFlow()

    init {
        loadNextQuestion()
    }

    fun loadNextQuestion() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)

            when (val response = repository.getNextQuestion(_uiState.value.currentGlobalId)) {
                is QuestionResponse.Success -> {
                    _uiState.value = _uiState.value.copy(
                        currentQuestion = response.question,
                        selectedOption = null,
                        isAnswerSubmitted = false,
                        isLoading = false,
                        isCompleted = false,
                        currentGlobalId = response.question.globalId
                    )
                }
                is QuestionResponse.Completed -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        isCompleted = true
                    )
                }
                is QuestionResponse.Error -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        error = response.error
                    )
                }
            }
        }
    }

    fun loadPreviousQuestion() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)

            when (val response = repository.getPreviousQuestion(_uiState.value.currentGlobalId)) {
                is QuestionResponse.Success -> {
                    // For history view, show as already answered
                    _uiState.value = _uiState.value.copy(
                        currentQuestion = response.question,
                        selectedOption = null, // Don't highlight selection in history
                        isAnswerSubmitted = true, // Show explanation
                        isLoading = false,
                        currentGlobalId = response.question.globalId
                    )
                }
                is QuestionResponse.Completed -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        isCompleted = true
                    )
                }
                is QuestionResponse.Error -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        error = response.error
                    )
                }
            }
        }
    }

    fun selectOption(option: Option) {
        val currentQuestion = _uiState.value.currentQuestion ?: return

        // Don't allow changing answer after submission
        if (_uiState.value.isAnswerSubmitted) return

        val isCorrect = option.isCorrect

        _uiState.value = _uiState.value.copy(
            selectedOption = option,
            isAnswerSubmitted = true
        )

        // Submit answer to backend
        viewModelScope.launch {
            repository.submitAnswer(currentQuestion.globalId, isCorrect)
        }
    }

    fun getCorrectOption(): Option? {
        return _uiState.value.currentQuestion?.options?.find { it.isCorrect }
    }

    fun retry() {
        _uiState.value = _uiState.value.copy(error = null)
        loadNextQuestion()
    }
}
