package com.obgynmastery.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.obgynmastery.app.ui.screens.QuestionScreen
import com.obgynmastery.app.ui.theme.DarkBackground
import com.obgynmastery.app.ui.theme.ObgynMasteryTheme
import com.obgynmastery.app.viewmodel.QuestionViewModel

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ObgynMasteryTheme {
                ObgynMasteryApp()
            }
        }
    }
}

@Composable
fun ObgynMasteryApp(
    viewModel: QuestionViewModel = viewModel()
) {
    val uiState by viewModel.uiState.collectAsState()

    Scaffold(
        containerColor = DarkBackground
    ) { paddingValues ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .background(DarkBackground)
        ) {
            QuestionScreen(
                question = uiState.currentQuestion,
                selectedOption = uiState.selectedOption,
                isAnswerSubmitted = uiState.isAnswerSubmitted,
                isLoading = uiState.isLoading,
                isCompleted = uiState.isCompleted,
                error = uiState.error,
                onOptionSelected = { option ->
                    viewModel.selectOption(option)
                },
                onRetry = { viewModel.retry() },
                onSwipeLeft = {
                    viewModel.loadPreviousQuestion()
                },
                onSwipeRight = {
                    viewModel.loadNextQuestion()
                }
            )
        }
    }
}
