package com.obgynmastery.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import coil.request.ImageRequest
import com.obgynmastery.app.ui.theme.DarkBackground

// Color palette based on CSS guidelines
object MarkdownColors {
    val Background = Color(0xFF121212)
    val TextPrimary = Color(0xFFe0e0e0)        // Light gray text
    val TextWhite = Color(0xFFffffff)              // Pure white for headings
    val HeaderBlue = Color(0xFF90caf9)           // Light blue for headers
    val BoldRed = Color(0xFFff8a80)               // Soft red for emphasis
    val CodeBackground = Color(0xFF2c2c2c)        // Dark code background
    val BorderColor = Color(0xFF333333)          // Dark border
    val OptionBackground = Color(0xFF1e1e1e)      // Slightly lighter for options
    val CardBackground = Color(0xFF1e1e1e)       // Card background
}

@Composable
fun MarkdownRenderer(
    text: String,
    modifier: Modifier = Modifier,
    imageBaseUrl: String = "http://10.100.0.1:8001/api/images/",
    baseTextColor: Color = MarkdownColors.TextPrimary,
    isOption: Boolean = false
) {
    val context = LocalContext.current

    // Find all images in the text
    val imagePattern = remember(text) {
        Regex("!\\[.*?\\]\\((.*?)\\.jpeg\\)")
    }
    val imageRefs = remember(text) {
        imagePattern.findAll(text).map { it.groupValues[1] }.toList()
    }

    // Process markdown to annotated string
    val annotatedString = remember(text) {
        processMarkdown(text, baseTextColor)
    }

    Column(modifier = modifier) {
        // Render images first
        imageRefs.forEachIndexed { index, uuid ->
            val imageUrl = "$imageBaseUrl$uuid.jpeg"
            AsyncImage(
                model = ImageRequest.Builder(context)
                    .data(imageUrl)
                    .crossfade(true)
                    .build(),
                contentDescription = "Medical image ${index + 1}",
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = if (isOption) 10.dp else 15.dp)
                    .shadow(
                        elevation = 6.dp,
                        shape = RoundedCornerShape(8.dp),
                        ambientColor = Color.Black.copy(alpha = 0.3f),
                        spotColor = Color.Black.copy(alpha = 0.3f)
                    )
                    .clip(RoundedCornerShape(8.dp))
                    .background(MarkdownColors.Background)
                    .padding(1.dp), // Border effect
                contentScale = ContentScale.FillWidth
            )
        }

        // Render text with proper styling
        Text(
            text = annotatedString,
            modifier = Modifier.fillMaxWidth(),
            fontSize = 16.sp,
            lineHeight = 26.sp, // 1.6 * 16sp
            fontFamily = FontFamily.SansSerif,
            color = baseTextColor
        )
    }
}

private fun processMarkdown(text: String, baseColor: Color) = buildAnnotatedString {
    // Process line by line for proper list handling
    val lines = text.split("\n")

    lines.forEachIndexed { index, line ->
        val processedLine = processLine(line)
        append(processedLine)

        // Add newline except for last line
        if (index < lines.size - 1) {
            append("\n")
        }
    }
}

private fun processLine(line: String): AnnotatedString {
    return buildAnnotatedString {
        var remaining = line

        // First, check for headers (### Header or ## Header or # Header)
        val headerMatch = Regex("^#{1,6}\\s+(.+)$").find(remaining)
        if (headerMatch != null && headerMatch.range.first == 0) {
            val headerText = headerMatch.groupValues[1]
            val level = headerMatch.value.count { it == '#' }
            withStyle(SpanStyle(
                fontWeight = FontWeight.Bold,
                fontSize = when (level) {
                    1 -> 20.sp
                    2 -> 18.sp
                    else -> 17.sp
                },
                color = MarkdownColors.HeaderBlue
            )) {
                append(headerText)
            }
            return@buildAnnotatedString
        }

        // Check if it's a list item (starts with * or - at beginning of line, possibly with indentation)
        // Matches: "* text", "- text", "*   text", "-   text"
        val bulletMatch = Regex("^([*-])\\s+(.+)$").find(remaining)
        if (bulletMatch != null && bulletMatch.range.first == 0) {
            // It's a list item
            withStyle(SpanStyle(color = MarkdownColors.HeaderBlue)) {
                append("  • ")
            }
            // Process the rest of the line (but not as a list item)
            processInlineMarkdown(bulletMatch.groupValues[2])
            return@buildAnnotatedString
        }

        // Not a list item or header - process inline markdown
        processInlineMarkdown(remaining)
    }
}

private fun AnnotatedString.Builder.processInlineMarkdown(text: String) {
    var remaining = text
    var lastEnd = 0

    // Find all bold (**text**) and italic (*text*) patterns
    // Order matters: bold first, then italic
    val combinedPattern = Regex("\\*\\*(.+?)\\*\\*|\\*(.+?)\\*|`(.+?)`")

    val matches = combinedPattern.findAll(remaining).toList()

    matches.forEach { match ->
        // Append text before this match
        if (match.range.first > lastEnd) {
            append(remaining.substring(lastEnd, match.range.first))
        }

        when {
            // Bold: **text**
            match.groupValues[1].isNotEmpty() -> {
                withStyle(SpanStyle(
                    fontWeight = FontWeight.Bold,
                    color = MarkdownColors.BoldRed
                )) {
                    append(match.groupValues[1])
                }
            }
            // Italic: *text*
            match.groupValues[2].isNotEmpty() -> {
                withStyle(SpanStyle(
                    fontStyle = FontStyle.Italic,
                    color = MarkdownColors.TextPrimary
                )) {
                    append(match.groupValues[2])
                }
            }
            // Code: `text`
            match.groupValues[3].isNotEmpty() -> {
                withStyle(SpanStyle(
                    background = MarkdownColors.CodeBackground,
                    fontFamily = FontFamily.Monospace,
                    fontWeight = FontWeight.Medium
                )) {
                    append(" ${match.groupValues[3]} ")
                }
            }
        }

        lastEnd = match.range.last + 1
    }

    // Append any remaining text
    if (lastEnd < remaining.length) {
        append(remaining.substring(lastEnd))
    }
}
