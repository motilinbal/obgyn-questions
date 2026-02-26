# OBGYN Questions Collection - Summary

## Database Overview

- **Database Name**: `obgyn`
- **Collections**: `questions`, `images`, `questions_old`

## Questions Collection Schema

Each document in the `questions` collection has the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | MongoDB unique identifier |
| `test_name` | String | Year of the exam (e.g., "2020", "2025", "2024_1", "2024_2") |
| `question_number` | Integer | Question number within the test |
| `question_text` | String | The MCQ scenario/question body |
| `options` | Array | Array of option objects |
| `explanation` | String | AI-generated explanation |

### Options Array Structure

Each option is an object with:
```json
{
  "content": "Option text here",
  "isCorrect": true or false
}
```

## Collection Statistics

- **Total Questions**: 1,050
- **Questions per Test**:
  - 2020: 150 questions
  - 2021: 150 questions
  - 2022: 150 questions
  - 2023: 150 questions
  - 2024_1: 150 questions
  - 2024_2: 150 questions
  - 2025: 150 questions

## Images Collection

- **Total Images**: 114
- **Schema**:
  - `_id`: UUID string (matches image filename without extension)
  - `description`: Detailed text description of the image
  - `analysis`: AI-generated interpretation

## Images Folder

### Image Files on Disk
- **Location**: `/images/`
- **Count**: 114 images (matching MongoDB collection)
- **Naming**: UUID format with `.jpeg` extension
- **Example**: `2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`

### Image Matching Logic

The system uses a two-step lookup to display images in questions:

1. **Question text** contains markdown image reference:
   ```
   ![histology](2f092496-dee5-43c1-b79c-098eb242ba91.jpeg)
   ```

2. **show_question.py** script performs the lookup:
   - Extract filename from markdown: `2f092-43c1496-dee5-b79c-098eb242ba91.jpeg`
   - Strip extension to get UUID: `2f092496-dee5-43c1-b79c-098eb242ba91`
   - Lookup in `images` collection by `_id`
   - Replace markdown reference with description text

### Verification
- All 114 images exist in both MongoDB and on disk
- MongoDB `_id` values match filenames (without .jpeg extension)
- Image descriptions are displayed inline when showing questions

## Validation Criteria

The validation script (`validate_questions.js`) checks for:

| Check | Threshold |
|-------|-----------|
| Question text minimum length | 20 characters |
| Options count | At least 2 options |
| Correct answer | At least 1 option marked `isCorrect: true` |
| Explanation minimum length | 500 characters |
| Explanation minimum words | 100 words |

## Problems Found and Fixed

During this session, 7 problematic questions were identified and fixed:

### 1. Test 2022, Question #27 (`69628b1705c041707c88b0a6`)
- **Issue**: Truncated explanation (184 chars) + wrong correct answer
- **Fix**: Changed correct answer from "SIL due to Squamous cell carcinoma" to "VIN III due to lichen sclerosus"
- **New Explanation Length**: 8,365 characters

### 2. Test 2022, Question #102 (`69628b7405c041707c88b0f1`)
- **Issue**: Truncated explanation (451 chars) + multiple correct answers flagged (options 1 and 3)
- **Fix**: Changed to only option 3 ("Increase in triglycerides") as correct
- **New Explanation Length**: 6,294 characters

### 3. Test 2024_1, Question #147 (`69628d5097609809cd315985`)
- **Issue**: Truncated explanation (230 chars) + wrong answer (LH amplitude higher in obese PCOS is medically incorrect)
- **Fix**: Rewrote entire question and options; changed correct answer to option 1
- **New Explanation Length**: 6,193 characters

### 4. Test 2025, Question #4 (`69628ece2d070e1d22052e21`)
- **Issue**: Truncated explanation (376 chars) + wrong correct answer
- **Fix**: Changed correct answer from "TP-PA" to "Treponema pallidum PCR from suspicious lesion"
- **New Explanation Length**: 7,661 characters

### 5. Test 2025, Question #37 (`69628efa2d070e1d22052e42`)
- **Issue**: Missing explanation + ALL 4 options marked correct (data error)
- **Fix**: Changed to only option 3 ("Trisomy 18") as correct
- **New Explanation Length**: 6,187 characters

### 6. Test 2025, Question #74 (`69628f292d070e1d22052e67`)
- **Issue**: Missing explanation + 5 options instead of 4 + wrong correct answer (QUICKI 0.4 indicates sensitivity, not resistance)
- **Fix**: Changed correct answer to option 5 (HOMA-IR - 3.0)
- **New Explanation Length**: 6,813 characters

### 7. Test 2025, Question #77 (`69628f2d2d070e1d22052e6a`)
- **Issue**: Missing explanation + wrong correct answer
- **Fix**: Changed correct answer to option 4 ("The androgen level is too high")
- **New Explanation Length**: 14,231 characters

## Scripts and Tools Created

### 1. `show_question.py`
A Python script to display questions in human-friendly format:
- Takes MongoDB ObjectId as command-line argument
- Replaces image references with descriptions from the images collection
- Options displayed as bullets (no enumeration)
- Marks correct answer with `[CORRECT]`

**Usage**:
```bash
python show_question.py <mongo_id>
```

### 2. `validate_questions.js`
A MongoDB validation script (JavaScript/mongosh):
- Validates all questions in the collection
- Checks for missing/empty fields
- Validates explanation length and word count
- Generates a markdown report

**Usage**:
```bash
mongosh --quiet -f validate_questions.js
```

## Key Learnings

1. **Question Format**: Questions use markdown-style image references (`![alt](filename)`) that should be replaced with descriptions from the images collection when displaying.

2. **Multiple Correct Answers**: While some questions may legitimately have multiple correct answers, this should be intentional and clearly flagged. The original data had errors where all options were marked correct.

3. **Medical Accuracy**: Some questions had medically incorrect answers that needed fixing:
   - LH pulse amplitude is higher in **lean** PCOS, not obese
   - QUICKI > 0.4 indicates insulin **sensitivity**, not resistance
   - High androgens actually **promote** bleeding via aromatization to estrogen

4. **Explanation Quality**: Explanations should be comprehensive (500+ chars, 100+ words) to provide educational value.

5. **Option Text Errors**: Some option texts contained errors (e.g., "TP-PA from a lesion" when TP-PA is a blood test) that needed correction.

## Validation Results

After fixes:
- **Total Questions**: 1,050
- **Questions with Issues**: 0
- **All validation checks**: PASSED
