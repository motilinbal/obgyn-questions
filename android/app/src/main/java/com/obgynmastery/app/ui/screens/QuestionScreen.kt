package com.obgynmastery.app.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.obgynmastery.app.data.model.Option
import com.obgynmastery.app.data.model.Question
import com.obgynmastery.app.ui.components.MarkdownRenderer
import com.obgynmastery.app.ui.theme.CardBackground
import com.obgynmastery.app.ui.theme.CorrectGreen
import com.obgynmastery.app.ui.theme.DarkBackground
import com.obgynmastery.app.ui.theme.IncorrectRed
import com.obgynmastery.app.ui.theme.OptionBackground
import com.obgynmastery.app.ui.theme.OptionBackgroundSelected
import com.obgynmastery.app.ui.theme.TextPrimary
import com.obgynmastery.app.ui.theme.TextSecondary
import kotlin.math.abs
import kotlin.math.roundToInt

@Composable
fun QuestionScreen(
    question: Question?,
    selectedOption: Option?,
    isAnswerSubmitted: Boolean,
    isLoading: Boolean,
    isCompleted: Boolean,
    error: String?,
    onOptionSelected: (Option) -> Unit,
    onRetry: () -> Unit,
    onSwipeLeft: () -> Unit,
    onSwipeRight: () -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .fillMaxSize()
            .background(DarkBackground)
    ) {
        when {
            isLoading -> {
                CircularProgressIndicator(
                    modifier = Modifier.align(Alignment.Center),
                    color = TextPrimary
                )
            }
            isCompleted -> {
                CompletionScreen(modifier = Modifier.align(Alignment.Center))
            }
            error != null -> {
                ErrorScreen(
                    error = error,
                    onRetry = onRetry,
                    modifier = Modifier.align(Alignment.Center)
                )
            }
            question != null -> {
                SwipeableQuestionContent(
                    question = question,
                    selectedOption = selectedOption,
                    isAnswerSubmitted = isAnswerSubmitted,
                    onOptionSelected = onOptionSelected,
                    onSwipeLeft = onSwipeLeft,
                    onSwipeRight = onSwipeRight
                )
            }
        }
    }
}

@Composable
private fun SwipeableQuestionContent(
    question: Question,
    selectedOption: Option?,
    isAnswerSubmitted: Boolean,
    onOptionSelected: (Option) -> Unit,
    onSwipeLeft: () -> Unit,
    onSwipeRight: () -> Unit
) {
    val density = LocalDensity.current
    val screenWidthPx = with(density) { 300.dp.toPx() }
    var totalDragX by remember { mutableFloatStateOf(0f) }
    val context = LocalContext.current

    fun copyQuestionToClipboard() {
        if (!isAnswerSubmitted) return

        val sb = StringBuilder()
        sb.appendLine(question.questionText)
        sb.appendLine()
        question.options.forEach { option ->
            sb.appendLine("- ${option.content}")
        }
        sb.appendLine()
        sb.appendLine("## Explanation")
        sb.appendLine(question.explanation)

        val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        val clip = ClipData.newPlainText("OBGYN Question", sb.toString())
        clipboard.setPrimaryClip(clip)
        Toast.makeText(context, "Question copied to clipboard", Toast.LENGTH_SHORT).show()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .pointerInput(Unit) {
                detectHorizontalDragGestures(
                    onDragEnd = {
                        val threshold = screenWidthPx / 4
                        // Swipe right (positive) -> previous
                        if (totalDragX > threshold && isAnswerSubmitted) {
                            onSwipeLeft()
                        }
                        // Swipe left (negative) -> next
                        else if (totalDragX < -threshold) {
                            onSwipeRight()
                        }
                        totalDragX = 0f
                    },
                    onDragCancel = { totalDragX = 0f },
                    onHorizontalDrag = { change, dragAmount ->
                        change.consume()
                        totalDragX += dragAmount
                    }
                )
            }
            .pointerInput(isAnswerSubmitted) {
                if (isAnswerSubmitted) {
                    detectTapGestures(
                        onLongPress = { copyQuestionToClipboard() }
                    )
                }
            }
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp)
        ) {
            // Scrollable content
            Column(
                modifier = Modifier
                    .weight(1f)
                    .verticalScroll(rememberScrollState())
            ) {
                // Header
                Text(
                    text = "${question.testName} - Question ${question.questionNumber}",
                    style = MaterialTheme.typography.labelMedium,
                    color = TextSecondary,
                    modifier = Modifier.padding(bottom = 16.dp)
                )

                // Question text with markdown support
                MarkdownRenderer(
                    text = question.questionText,
                    modifier = Modifier.padding(bottom = 24.dp)
                )

                // Options
                question.options.forEach { option ->
                    OptionButton(
                        option = option,
                        isSelected = selectedOption == option,
                        isAnswerSubmitted = isAnswerSubmitted,
                        onClick = { onOptionSelected(option) }
                    )
                    Spacer(modifier = Modifier.height(12.dp))
                }

                // Explanation (shows after answering)
                AnimatedVisibility(
                    visible = isAnswerSubmitted,
                    enter = fadeIn() + expandVertically(),
                    exit = fadeOut() + shrinkVertically()
                ) {
                    Column(modifier = Modifier.padding(top = 16.dp)) {
                        Text(
                            text = "Explanation",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            color = CorrectGreen,
                            modifier = Modifier.padding(bottom = 8.dp)
                        )

                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(8.dp))
                                .background(CardBackground)
                                .padding(16.dp)
                        ) {
                            MarkdownRenderer(
                                text = question.explanation,
                                baseTextColor = TextPrimary
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(40.dp))

                // DEBUG: Temporary navigation buttons
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly
                ) {
                    androidx.compose.material3.TextButton(
                        onClick = { onSwipeLeft() }
                    ) {
                        Text("← Prev", color = TextSecondary)
                    }
                    androidx.compose.material3.TextButton(
                        onClick = { onSwipeRight() },
                        enabled = isAnswerSubmitted
                    ) {
                        Text("Next →", color = if (isAnswerSubmitted) TextPrimary else TextSecondary)
                    }
                }
            }
        }
    }
}

@Composable
private fun OptionButton(
    option: Option,
    isSelected: Boolean,
    isAnswerSubmitted: Boolean,
    onClick: () -> Unit
) {
    // Only show color for the selected option
    val backgroundColor = when {
        isAnswerSubmitted && isSelected && option.isCorrect -> CorrectGreen
        isAnswerSubmitted && isSelected && !option.isCorrect -> IncorrectRed
        isSelected -> OptionBackgroundSelected
        else -> OptionBackground
    }

    val borderColor = when {
        isAnswerSubmitted && isSelected -> backgroundColor
        isSelected -> TextSecondary
        else -> Color.Transparent
    }

    Box(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(backgroundColor)
            .border(2.dp, borderColor, RoundedCornerShape(12.dp))
            .clickable(enabled = !isAnswerSubmitted) { onClick() }
            .padding(16.dp)
    ) {
        MarkdownRenderer(
            text = option.content,
            baseTextColor = TextPrimary
        )
    }
}

@Composable
private fun CompletionScreen(modifier: Modifier = Modifier) {
    Column(
        modifier = modifier,
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(
            text = "Congratulations!",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = CorrectGreen,
            textAlign = TextAlign.Center
        )
        Spacer(modifier = Modifier.height(16.dp))
        Text(
            text = "You've mastered all the questions!",
            style = MaterialTheme.typography.bodyLarge,
            color = TextSecondary,
            textAlign = TextAlign.Center
        )
    }
}

@Composable
private fun ErrorScreen(
    error: String,
    onRetry: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier,
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(
            text = "Error",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = IncorrectRed,
            textAlign = TextAlign.Center
        )
        Spacer(modifier = Modifier.height(16.dp))
        Text(
            text = error,
            style = MaterialTheme.typography.bodyLarge,
            color = TextSecondary,
            textAlign = TextAlign.Center
        )
        Spacer(modifier = Modifier.height(24.dp))
        Box(
            modifier = Modifier
                .clip(RoundedCornerShape(8.dp))
                .background(OptionBackground)
                .clickable { onRetry() }
                .padding(horizontal = 24.dp, vertical = 12.dp)
        ) {
            Text(
                text = "Retry",
                style = MaterialTheme.typography.bodyMedium,
                color = TextPrimary
            )
        }
    }
}
