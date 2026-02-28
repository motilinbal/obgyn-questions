from fastapi import APIRouter, HTTPException, Query
from pymongo import DESCENDING, ASCENDING
from typing import Optional
from database import get_db

router = APIRouter()


def sanitize_question(doc: dict) -> dict:
    """Remove internal MongoDB fields and return clean question."""
    if doc is None:
        return None
    return {
        "global_id": doc.get("global_id"),
        "test_name": doc.get("test_name"),
        "question_number": doc.get("question_number"),
        "question_text": doc.get("question_text"),
        "options": doc.get("options", []),
        "explanation": doc.get("explanation"),
        "seen": doc.get("seen", False),
        "answered_correctly": doc.get("answered_correctly", False),
    }


@router.get("/questions/next")
def get_next_question(current_global_id: int = Query(0, ge=0)):
    """
    Get the next question - deterministic based on global_id order.
    Swipe right from question N should ALWAYS go to the same question.

    Priority:
    1. First pass ALL unseen questions in order (starting from current+1)
    2. Only after ALL unseen are done, show incorrectly answered questions
    3. Wrap around circularly
    """
    db = get_db()
    questions = db["questions"]

    # Get total count for wrap-around
    total = questions.count_documents({})

    # Start from current + 1
    next_id = current_global_id + 1
    if next_id > total:
        next_id = 1

    # First pass: ONLY unseen questions
    for i in range(total):
        check_id = ((next_id - 1 + i) % total) + 1
        question = questions.find_one({"global_id": check_id})

        if question is None:
            continue

        seen = question.get("seen", False)

        if not seen:
            # Unseen - return immediately
            return sanitize_question(question)

    # Second pass: Only seen & incorrectly answered (for review)
    for i in range(total):
        check_id = ((next_id - 1 + i) % total) + 1
        question = questions.find_one({"global_id": check_id})

        if question is None:
            continue

        seen = question.get("seen", False)
        answered_correctly = question.get("answered_correctly", False)

        if seen and not answered_correctly:
            # Seen but answered incorrectly - for review
            return sanitize_question(question)

    # All questions mastered
    return {
        "status": "COMPLETED",
        "message": "Congratulations! You've mastered all questions!"
    }


@router.get("/questions/previous")
def get_previous_question(current_global_id: int = Query(1, ge=1)):
    """
    Get the previous question - deterministic based on global_id order.
    Swipe left from question N should ALWAYS go to the same question.

    Logic:
    1. Try global_id - 1 (previous in sequence)
    2. Only show if it was seen (answered)
    3. Keep going backwards until finding seen question
    4. Wrap around circularly
    """
    db = get_db()
    questions = db["questions"]

    # Get total count for wrap-around
    total = questions.count_documents({})

    # Try global_id - 1 first (deterministic)
    prev_id = current_global_id - 1
    if prev_id < 1:
        prev_id = total  # Wrap to end

    # Try each question in reverse order until we find one that was seen
    for i in range(total):
        check_id = ((prev_id - 1 - i + total) % total) + 1
        question = questions.find_one({"global_id": check_id})

        if question is None:
            continue

        seen = question.get("seen", False)

        if seen:
            # Only show questions that have been answered
            return sanitize_question(question)

    # No questions have been seen yet
    return {
        "global_id": 0,
        "test_name": "",
        "question_number": 0,
        "question_text": "No questions have been answered yet. Answer some questions first to build your history.",
        "options": [],
        "explanation": "",
        "seen": False,
        "answered_correctly": False
    }


@router.get("/questions/{global_id}")
def get_question(global_id: int):
    """Get a specific question by global_id."""
    db = get_db()
    questions = db["questions"]

    question = questions.find_one({"global_id": global_id})

    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    return sanitize_question(question)


@router.patch("/questions/{global_id}/answer")
def submit_answer(global_id: int, is_correct: bool = Query(...)):
    """
    Submit an answer for a question.
    Updates seen and answered_correctly fields.
    """
    db = get_db()
    questions = db["questions"]

    result = questions.update_one(
        {"global_id": global_id},
        {"$set": {"seen": True, "answered_correctly": is_correct}}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Question not found")

    return {"status": "success", "global_id": global_id, "is_correct": is_correct}


@router.get("/questions/{global_id}/answer")
def check_answer(global_id: int):
    """Get the correct answer for a question (for verification)."""
    db = get_db()
    questions = db["questions"]

    question = questions.find_one({"global_id": global_id})

    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    # Find correct option(s)
    correct_options = [
        opt["content"] for opt in question.get("options", [])
        if opt.get("isCorrect", False)
    ]

    return {
        "global_id": global_id,
        "correct_options": correct_options
    }
