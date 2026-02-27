#!/usr/bin/env python3
"""
Reset script to clear user progress on questions.

This resets 'seen' and 'answered_correctly' fields to their defaults (False)
for all questions. All other question fields remain unchanged.

Usage:
    python reset_progress.py [--dry-run]
"""

import sys
from pymongo import MongoClient
from database import get_db


def snapshot_questions(db):
    """Take a snapshot of key fields before reset for verification."""
    questions = db.questions

    # Get all questions with their key immutable fields
    snapshot = {}
    for doc in questions.find({}, {
        "_id": 1,
        "global_id": 1,
        "test_name": 1,
        "question_number": 1,
        "question_text": 1,
        "options": 1,
        "explanation": 1,
        "seen": 1,
        "answered_correctly": 1
    }):
        snapshot[doc["global_id"]] = {
            "_id": str(doc["_id"]),
            "global_id": doc["global_id"],
            "test_name": doc.get("test_name"),
            "question_number": doc.get("question_number"),
            "question_text": doc.get("question_text"),
            "options": doc.get("options"),
            "explanation": doc.get("explanation"),
            "seen": doc.get("seen"),
            "answered_correctly": doc.get("answered_correctly")
        }

    return snapshot


def verify_preservation(before_snapshot, after_snapshot):
    """Verify all fields except seen/answered_correctly are unchanged."""
    errors = []

    # Check same number of questions
    if len(before_snapshot) != len(after_snapshot):
        errors.append(f"Question count changed: {len(before_snapshot)} -> {len(after_snapshot)}")
        return errors

    for global_id in before_snapshot:
        if global_id not in after_snapshot:
            errors.append(f"Question {global_id} missing after reset")
            continue

        before = before_snapshot[global_id]
        after = after_snapshot[global_id]

        # Verify immutable fields
        if before["_id"] != after["_id"]:
            errors.append(f"global_id={global_id}: _id changed from {before['_id']} to {after['_id']}")

        if before["test_name"] != after["test_name"]:
            errors.append(f"global_id={global_id}: test_name changed from {before['test_name']} to {after['test_name']}")

        if before["question_number"] != after["question_number"]:
            errors.append(f"global_id={global_id}: question_number changed from {before['question_number']} to {after['question_number']}")

        if before["question_text"] != after["question_text"]:
            errors.append(f"global_id={global_id}: question_text changed")

        if before["options"] != after["options"]:
            errors.append(f"global_id={global_id}: options changed")

        if before["explanation"] != after["explanation"]:
            errors.append(f"global_id={global_id}: explanation changed")

    return errors


def reset_all_progress(dry_run=False):
    """Reset seen and answered_correctly for all questions."""
    db = get_db()
    questions = db.questions

    # Take snapshot before
    print("Taking snapshot before reset...")
    before_snapshot = snapshot_questions(db)
    print(f"  Snapshot taken for {len(before_snapshot)} questions\n")

    if dry_run:
        print("[DRY RUN] Would reset the following:")
        print(f"  - {len(before_snapshot)} questions would have seen = False")
        print(f"  - {len(before_snapshot)} questions would have answered_correctly = False")
        return

    # Perform reset
    print("Resetting progress...")
    result = questions.update_many(
        {},  # Match all documents
        {"$set": {"seen": False, "answered_correctly": False}}
    )

    print(f"  Updated {result.modified_count} questions\n")

    # Take snapshot after
    print("Verifying preservation...")
    after_snapshot = snapshot_questions(db)

    # Verify preservation
    errors = verify_preservation(before_snapshot, after_snapshot)

    if errors:
        print("\nERRORS FOUND:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    else:
        print("  All fields preserved correctly!")

    # Final status
    seen_count = questions.count_documents({"seen": True})
    correct_count = questions.count_documents({"answered_correctly": True})

    print(f"\nFinal state:")
    print(f"  Total questions: {len(after_snapshot)}")
    print(f"  Questions with seen=True: {seen_count}")
    print(f"  Questions with answered_correctly=True: {correct_count}")

    if seen_count == 0 and correct_count == 0:
        print("\nReset completed successfully!")
    else:
        print("\nWARNING: Some fields may not have been reset properly")


if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv

    if dry_run:
        print("Running in DRY RUN mode - no changes will be made\n")

    print("Resetting user progress on all questions...\n")
    reset_all_progress(dry_run=dry_run)
