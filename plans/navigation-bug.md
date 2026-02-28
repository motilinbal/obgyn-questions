# OBGYN Mastery App - Navigation Bug Summary

## Problem Description

The swipe navigation in the Android app is not working as designed. There are two main issues:

### Issue 1: Swipe Directions Are Inverted
- When user swipes RIGHT (finger moves left to right), it loads the NEXT question
- When user swipes LEFT (finger moves right to left), it loads the PREVIOUS question

**Expected behavior:**
- Swipe RIGHT → Next question (higher global_id)
- Swipe LEFT → Previous question (lower global_id)

### Issue 2: "Next" Shows Seen Questions
Even after fixing direction, there's a logic bug:
- Swiping right from a solved question shows ANOTHER solved question instead of an unseen one
- It should only show unseen questions, or (after all unseen are done) incorrectly answered ones

## Design Intent (from plans/overview.md)

### Mastery Loop Priority System:
1. **Swipe RIGHT** (forward):
   - Priority 1: Unseen questions in order
   - Priority 2: Only after ALL unseen are done → incorrectly answered questions
   - Circular wrap-around

2. **Swipe LEFT** (backward):
   - Only show previously SEEN (answered) questions
   - In reverse global_id order
   - Circular wrap-around

3. **Swipe RIGHT Lock**: Cannot swipe right until the current question is answered

## What We've Tried

### Backend Changes (questions.py):
1. First attempt: Single-pass logic (returned seen+incorrect immediately) - BROKEN
2. Second attempt: Two-pass logic (first pass unseen, second pass incorrect) - FIXED

### Android Changes (QuestionScreen.kt):
1. Added `isAnswerSubmitted` check for swipe right - blocks until answered
2. Multiple iterations on swipe direction detection using `detectHorizontalDragGestures`

## Current State

- Backend logic: Fixed (two-pass algorithm works correctly)
- Swipe directions: Still inverted on physical phone
- The user reports:
  - Swipe RIGHT → shows same solved question
  - Swipe LEFT → shows new unsolved question

## Test Case (Current Database State)
- Q1: seen=true, correct=false
- Q2: seen=true, correct=true
- Q3 onwards: unseen

**Expected from Q1:**
- Swipe RIGHT → Q3 (first unseen)
- Swipe LEFT → Q0 (placeholder: no previous seen question before Q1)

**Actual:**
- Swipe RIGHT → shows solved question (possibly Q1 again or Q2)
- Swipe LEFT → shows Q2 (the next question!)

## Files Modified
- `backend/routers/questions.py` - API logic for next/previous
- `android/app/src/main/java/com/obgynmastery/app/ui/screens/QuestionScreen.kt` - Swipe gesture handling

## Next Steps
1. Fix swipe direction in Android (likely need to invert offsetX)
2. Verify the two-pass algorithm works correctly
3. Test end-to-end flow
