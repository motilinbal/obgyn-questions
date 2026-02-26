**Vision Statement: The OBGYN Mastery App**

The OBGYN Mastery App is a private, bespoke Android application designed exclusively for deep-focus medical study. At its core, it is a streamlined, self-hosted learning engine built to conquer a rigorous database of 1,050 complex Obstetrics and Gynecology multiple-choice questions. Driven by a secure Python backend and accessed purely via a personal VPN, the application deliberately bypasses the clutter, subscriptions, and generalized features of commercial study tools. It is engineered from the ground up for a single user with a single goal: uncompromising clinical mastery.

To facilitate this, the app features a distraction-free, dark-mode-only interface that minimizes eye strain and cognitive load during intensive study sessions. The true innovation, however, lies in its seamless "Mastery Loop." Navigation is stripped down to intuitive left-and-right swipe gestures, treating the database like a dynamic, intelligent textbook. As the user swipes forward, a backend algorithm prioritizes unseen questions and systematically forces the user to confront previous incorrect answers, ensuring no knowledge gap is left unresolved. Combined with rich, markdown-formatted explanations and securely rendered diagnostic images, the app provides immediate, high-yield feedback—transforming a static question bank into a relentless and highly effective personalized study environment.

---

**Would you like me to combine this opening with the master overview from the previous step into one single, cohesive document that you can copy and paste into your project notes?**

## 🏗️ System Architecture

The system is designed to be fully private, lightweight, and maintained entirely by you.

* **Network:** A private VPN connection ensuring the app only communicates securely with your local server. No public exposure, no complex authentication required.
* **Backend Server:** A Python-based API (FastAPI or Flask) running on your server, responsible for querying the database, serving images, and tracking your progress.
* **Database:** MongoDB, housing the `obgyn` database.
* **Client:** A native Android application built with Kotlin and Jetpack Compose, designed specifically for offline-style, rapid-fire studying.

---

## 🗄️ Database Schema & Data Strategy

The app utilizes your existing collection of 1,050 OBGYN questions. We are leveraging your current structure while injecting a few new fields to power the app's tracking logic.

### 1. The `questions` Collection

Based on your schema, each document currently contains:

* `_id`: MongoDB ObjectId.
* `test_name` & `question_number`: Origin tracking (e.g., "2024_1", #147).
* `question_text`: The MCQ scenario in Markdown.
* `options`: An array of objects, each containing `content` (String) and `isCorrect` (Boolean).
* `explanation`: A detailed, AI-generated Markdown explanation (minimum 500 characters).

**The App Additions (To be added via a setup script):**

* `seen` (Boolean, default: `false`): Tracks if the question has been viewed.
* `answered_correctly` (Boolean, default: `false`): Tracks mastery.
* `global_id` (Integer, 1 to 1,050): A sequential number assigned to every question to allow for mathematically perfect chronological navigation.

### 2. The `images` Collection & File Storage

* You have 114 images stored locally in an `/images/` directory on your server.
* Images are named using a UUID format with a `.jpeg` extension (e.g., `2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`).
* The `images` database collection maps these UUIDs to text descriptions and AI analysis.

---

## 🎨 UI/UX Design: The "Dark Mode" Study Interface

The Android interface is built strictly for high readability and low cognitive load.

* **Pure Dark Mode:** A forced dark theme (deep blacks/grays) to reduce eye strain during long study sessions.
* **Minimalist Question Block:** Generous spacing and padding. Markdown support ensures bolding, lists, and structure are respected.
* **The Options (Buttons):** Standard A/B/C/D enumerations are stripped away. Instead, large, wide, rounded-rectangle buttons present the text cleanly, offering an easy, comfortable touch target.
* **The Explanation Reveal:** Explanations are hidden by default. Once an option is tapped, the rich Markdown explanation smoothly expands below the options.
* **Scrollable Canvas:** The entire screen (Question + Options + Explanation) exists within a vertical scroll view. You can read the long explanation and effortlessly scroll back up to see the question context.

---

## ⚙️ The "Mastery Loop" & Navigation Logic

This is the engine of the app. Instead of physical buttons, navigation is handled via a `HorizontalPager` (swipe left/right).

### 1. Swiping Right (Moving Forward)

Swiping right is locked until you answer the current question. Once answered, swiping right requests the "next" question from the Python backend based on a strict priority tier:

* **Priority 1 (The First Pass):** The backend queries for `{"seen": false}`. It orders by `global_id` ascending. This ensures you see all 1,050 questions once.
* **Priority 2 (The Review Pass):** Once Priority 1 is exhausted (0 results), the backend queries for `{"seen": true, "answered_correctly": false}`. It feeds you the questions you got wrong, in database order.
* **Priority 3 (Victory):** If both queries return 0 results, you have answered every question correctly. The app displays a "Congratulations" completion screen.

### 2. Answering a Question

* You tap an option. The app checks the local `isCorrect` boolean from the options array.
* **Visual Feedback:** The tapped button flashes dark green (correct) or soft red (incorrect). The explanation expands below.
* **State Update:** The app instantly fires a background API call to update the database.
* If correct: `{"seen": true, "answered_correctly": true}`.
* If incorrect: `{"seen": true, "answered_correctly": false}`.



### 3. Swiping Left (Viewing History)

You can swipe left endlessly to review your past work.

* The app asks the backend for the previous question using the math: `{"seen": true, "global_id": {"$lt": current_global_id}}`, sorted descending.
* **Preserved State:** When you swipe left, the question is displayed in its "solved" state (the option you chose is colored, and the explanation is fully expanded). This allows for rapid review without the friction of re-answering.

---

## 🖼️ Markdown & Image Handling

Because the questions and explanations were generated by an LLM, rendering them beautifully is a top priority.

* **Markdown Renderer:** The Android app will use a Jetpack Compose Markdown library to format text natively.
* **Custom Image Interceptor:** The question text contains Markdown image tags like `![histology](uuid.jpeg)`.
* We will write a custom image getter in the app. When the Markdown parser detects an image tag, the app will extract the UUID, construct a VPN URL (e.g., `http://<server-ip>/images/uuid.jpeg`), and securely fetch/display the image inline directly from your server's `/images/` folder.


This is a crucial component to detail. In medical exams like OBGYN, images—such as ultrasounds, fetal heart rate tracings, or histology slides—are not just supplementary; they are the core of the clinical scenario.


### 🖼️ The Image Loading Architecture

To make the Markdown images appear natively within the app, we have to construct a custom pipeline that spans both your Python backend and the Android frontend.

#### 1. The Backend Role: Serving the Directory

Your server currently holds 114 images in a local directory named `/images/`. Your Python backend (e.g., FastAPI) needs to expose this directory securely over your VPN.

* **The Endpoint:** We will create a dedicated route, such as `GET /api/images/{filename}`.
* **The Logic:** When the Android app hits this endpoint, the backend will take the `{filename}` parameter (e.g., `2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`), locate it within the `/images/` folder, and return the raw file data with the proper MIME type (`image/jpeg`).
* **Security:** Because this is happening strictly over your private VPN connection, we don't need to implement complex token authentication for image retrieval. The firewall handles the security.

#### 2. The Android Role: Interception & Translation

This is where the magic happens on the client side. When the Jetpack Compose Markdown library parses your `question_text`, it will hit the `![alt](filename)` tag. We must intercept this process before the app tries to look for it on the open internet.

* **Custom Image Loader:** We will implement a custom image loader (using a modern Android library like **Coil**).
* **The Translation Map:** We will write a rule in the Markdown renderer: *Whenever you see an image link that does not start with `http`, assume it is a local UUID.*
* **URL Construction:** The app will automatically prepend your server's VPN IP address to the filename.
* *Original Markdown:* `2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`
* *Constructed Request:* `http://192.168.x.x:8000/api/images/2f092496-dee5-43c1-b79c-098eb242ba91.jpeg`


* **Execution:** The app fires the constructed request to the backend, downloads the image, and paints it directly into the text block.

#### 3. Caching & Performance (The Coil Library)

Medical images can be large, and downloading the same ultrasound over the VPN every time you review a question would waste bandwidth and cause stuttering as you swipe.

* **Memory & Disk Caching:** By using the Coil library on Android, image caching is handled automatically. The first time a question is rendered, Coil downloads the `.jpeg` and saves it to the phone's local cache.
* **Instant Review:** If you swipe left to review a question you solved 10 minutes ago, Coil bypasses the network entirely and loads the image instantly from the device's storage.

#### 4. UI/UX Considerations for Medical Images in Dark Mode

Since your app is strictly Dark Mode, we have to consider how medical images (which often have stark white backgrounds, like histology slides or text-heavy charts) will look against a `#121212` black background.

* **Visual Framing:** We will program the Compose UI to add a subtle, rounded, off-white border or a slight drop-shadow around the image container. This prevents white-background images from bleeding into the dark theme and maintains the clean, spacious aesthetic.
* **Loading States:** While Coil fetches the image over the VPN, we will display a minimalist, dark-themed loading shimmer or a subtle spinner in the exact dimensions of the image, so the text doesn't unexpectedly jump around once the image finally pops in.
* **Zooming (Optional but Recommended):** Medical questions often require inspecting fine details. We can wrap the image component in a modifier that allows you to tap the image to open it in a full-screen, pinch-to-zoom modal overlay.
