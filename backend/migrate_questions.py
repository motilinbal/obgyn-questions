#!/usr/bin/env python3
"""
Database Migration Script for OBGYN Mastery App

Adds required fields for the Mastery Loop functionality:
- global_id: Sequential integer (1-1050) for deterministic navigation
- seen: Boolean tracking if question has been viewed
- answered_correctly: Boolean tracking if user answered correctly
"""

from pymongo import MongoClient


def migrate_questions():
    """Run the migration on the questions collection."""
    client = MongoClient('mongodb://localhost:27017/')
    db = client['obgyn']
    questions = db['questions']

    # Get all questions sorted by test_name and question_number
    # This ensures consistent ordering for global_id assignment
    all_questions = list(questions.find().sort([
        ('test_name', 1),
        ('question_number', 1)
    ]))

    print(f"Found {len(all_questions)} questions to migrate")

    # Assign global_id sequentially
    for idx, q in enumerate(all_questions, start=1):
        global_id = idx

        # Update the document with new fields
        questions.update_one(
            {'_id': q['_id']},
            {
                '$set': {
                    'global_id': global_id,
                    'seen': False,
                    'answered_correctly': False
                }
            }
        )

        if idx % 100 == 0:
            print(f"Migrated {idx}/{len(all_questions)} questions...")

    print(f"Migration complete! Assigned global_id 1-{len(all_questions)}")

    # Verify migration
    sample = questions.find_one({'global_id': 1})
    print(f"\nVerification - First question (global_id=1):")
    print(f"  test_name: {sample.get('test_name')}")
    print(f"  question_number: {sample.get('question_number')}")
    print(f"  seen: {sample.get('seen')}")
    print(f"  answered_correctly: {sample.get('answered_correctly')}")


if __name__ == '__main__':
    migrate_questions()
