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
    Get the next question based on Mastery Loop priority:
    1. Unseen questions with global_id > current
    2. Incorrectly answered questions with global_id > current
    3. Wrap around to beginning if needed
    4. Return completion status if all mastered
    """
    db = get_db()
    questions = db["questions"]

    # Priority 1: Unseen questions
    next_unseen = questions.find_one(
        {"seen": False, "global_id": {"$gt": current_global_id}},
        sort=[("global_id", ASCENDING)]
    )

    if next_unseen:
        return sanitize_question(next_unseen)

    # Priority 2: Incorrectly answered (after current position)
    next_incorrect = questions.find_one(
        {"seen": True, "answered_correctly": False, "global_id": {"$gt": current_global_id}},
        sort=[("global_id", ASCENDING)]
    )

    if next_incorrect:
        return sanitize_question(next_incorrect)

    # Check if we need to wrap around to beginning
    # Try unseen from beginning
    first_unseen = questions.find_one(
        {"seen": False},
        sort=[("global_id", ASCENDING)]
    )
    if first_unseen:
        return sanitize_question(first_unseen)

    # Try incorrect from beginning
    first_incorrect = questions.find_one(
        {"seen": True, "answered_correctly": False},
        sort=[("global_id", ASCENDING)]
    )
    if first_incorrect:
        return sanitize_question(first_incorrect)

    # Priority 3: All questions mastered
    return {
        "status": "COMPLETED",
        "message": "Congratulations! You've mastered all questions!"
    }


@router.get("/questions/previous")
def get_previous_question(current_global_id: int = Query(1, ge=1)):
    """
    Get the previous question for history review.
    Returns the most recently seen question before current_global_id.
    """
    db = get_db()
    questions = db["questions"]

    prev_question = questions.find_one(
        {"seen": True, "global_id": {"$lt": current_global_id}},
        sort=[("global_id", DESCENDING)]
    )

    if prev_question:
        return sanitize_question(prev_question)

    # If no previous, wrap to the last seen question
    last_seen = questions.find_one(
        {"seen": True},
        sort=[("global_id", DESCENDING)]
    )

    if last_seen:
        return sanitize_question(last_seen)

    raise HTTPException(status_code=404, detail="No previous questions found")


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
