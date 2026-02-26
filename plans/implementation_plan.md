# Implementation Plan: OBGYN Mastery App

## 1. Executive Summary & Architecture

The OBGYN Mastery App is a private, self-hosted educational tool designed for intense, distraction-free study.

* **Infrastructure:** The system operates entirely behind a private VPN.
* **Backend:** A Python-based REST API (FastAPI recommended for native async support and speed).
* **Database:** MongoDB, utilizing the existing `obgyn` database which contains 1,050 questions.
* **Frontend:** A native Android application built using Kotlin and Jetpack Compose, strictly enforcing a Dark Mode UI.

---

## 2. Phase 1: Database Preparation & Migration

The existing MongoDB `questions` collection provides a solid foundation with fields like `test_name`, `question_text`, `options`, and `explanation`. However, to support the "Mastery Loop" navigation, a one-time migration script must be executed to augment the schema.

### 2.1 Schema Augmentation

A Python `pymongo` script will iterate over all 1,050 documents and inject three new fields:

* `seen` (Boolean): Default `false`.
* `answered_correctly` (Boolean): Default `false`.
* `global_id` (Integer): A sequential ID from 1 to 1050 to ensure deterministic, chronological left/right swiping.

### 2.2 Options Array Integrity

The team will rely on the existing `options` array structure, where each object contains a `content` string and an `isCorrect` boolean. The migration script should verify that no document relies on A/B/C/D enumerations within the `content` string itself.

---

## 3. Phase 2: Python Backend API (FastAPI)

The backend acts as the secure bridge between the MongoDB instance, the local file system, and the Android client.

### 3.1 Core Endpoints

* **`GET /api/questions/next?current_global_id={id}`**
* **Logic:** Implements the forward-swipe Mastery Loop.
* **Priority 1:** Queries `{"seen": false, "global_id": {"$gt": current_global_id}}`. Sorts by `global_id` ascending.
* **Priority 2:** If Priority 1 yields 0 results, queries `{"seen": true, "answered_correctly": false, "global_id": {"$gt": current_global_id}}`. If the end of the database is reached, it loops back to `global_id: 0`.
* **Priority 3 (Victory):** If both yield 0 results, returns a `204 No Content` or a specific `{ "status": "COMPLETED" }` payload.


* **`GET /api/questions/previous?current_global_id={id}`**
* **Logic:** Implements the backward-swipe history loop.
* **Query:** `{"seen": true, "global_id": {"$lt": current_global_id}}`. Sorts by `global_id` descending.


* **`PATCH /api/questions/{global_id}/answer`**
* **Payload:** `{"is_correct": true/false}`.
* **Logic:** Updates the document's `seen` to `true` and `answered_correctly` to the provided boolean.



### 3.2 Image Serving Endpoint

* **`GET /api/images/{uuid}`**
* **Logic:** Receives the UUID from the Markdown link (e.g., `2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`).
* **Action:** Reads the corresponding file from the local `/images/` directory and streams it back to the client with an `image/jpeg` MIME type.



---

## 4. Phase 3: Android App - Core Infrastructure & UI

The Android app will be built with Kotlin and Jetpack Compose.

### 4.1 UI/UX Specifications

* **Theme:** Hardcoded to Dark Mode (e.g., `#121212` background, off-white text). System light/dark toggles will be ignored.
* **Layout:** A single `VerticalScroll` container holding the question, the options, and the explanation.
* **Options (Buttons):** Large, rounded rectangles spanning the width of the screen. No prefix enumerations.
* **State Feedback:** Upon tapping, the selected button turns muted green (if `isCorrect` is true) or soft red (if false). Unselected buttons dim.
* **Explanation Block:** Hidden by default. Animated to expand (using Compose `AnimatedVisibility`) immediately upon an option being selected.

### 4.2 The `HorizontalPager` Navigation

* Navigation is exclusively handled by swiping left and right.
* **Swipe Right Lock:** The pager is locked from swiping right if the current question's local state is `UNANSWERED`. Tapping an option unlocks the right swipe.
* **Pre-fetching:** To ensure buttery smooth swiping, the Compose ViewModel will silently pre-fetch the `next` and `previous` questions into a memory buffer so the Pager does not stall on network calls during the gesture.

---

## 5. Phase 4: Markdown Rendering & Image Interception

Because the `question_text` and `explanation` fields contain markdown, a robust rendering engine is required on the Android client.

### 5.1 Markdown Library

* Use a library like `compose-markdown` or `Markwon` to handle bolding, lists, and structure.

### 5.2 Custom Image Pipeline (Coil Integration)

* **The Problem:** Image tags in the database look like `![histology](uuid.jpeg)`.
* **The Solution:** We will register a custom image loader in the Markdown parser.
* **Execution:** When the parser detects a `.jpeg` string that lacks an `http://` prefix, it will automatically prepend the VPN server IP address (e.g., `http://192.168.x.x:8000/api/images/uuid.jpeg`).
* **Caching:** The Coil library will be configured to aggressively cache these fetched images to the Android device's disk. This ensures that swiping left to review a previously answered question instantly loads the image without hitting the VPN again.