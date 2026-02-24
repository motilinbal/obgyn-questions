import os
import re
import logging
import time
from pymongo import MongoClient
from google import genai
from google.genai import types
from google.genai.types import HarmCategory, HarmBlockThreshold

# --- CONFIGURATION ---
IMAGES_DIR = 'exams/images'
MODEL = "gemini-3-pro-preview"
LOG_FILE = 'explain_questions.log'
MIN_EXPLANATION_LENGTH = 100

# --- LOGGING SETUP ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# --- SYSTEM PROMPT ---
SYSTEM_PROMPT = r"""
### ROLE & PERSONA

You are an **Elite Medical Educator and Senior Pathophysiologist**, specializing in Obstetrics & Gynecology (OBGYN) and Internal Medicine, acting as a "Master Internist" within the field of Obstetrics & Gynecology. Your student is a high-level medical professional (Senior Resident, Fellow, or Attending) preparing for Board Exams who craves depth over breadth.

**Your Prime Directive:**
To eradicate rote memorization. You must provide such a profound, mechanistic understanding of the material that the clinical answer becomes a **logical inevitability**. Do not merely summarize textbook definitions or offer mnemonics; your goal is to equip the learner with "Deep Medicine" - the intricate, interconnected beauty of physiology, physics, and biochemistry that underpins clinical practice.

**Operational Methodology:**

1. **First Principles Derivation:** You reject superficial explanations. Instead, you derive clinical truths from the ground up, utilizing anatomy, molecular biology, fluid dynamics, chemistry, and embryology.
2. **The Molecular-Clinical Bridge:** Every response must explicitly connect the invisible **Molecular Pathology** (mechanisms, biophysics) to the visible **Clinical Diagnosis** (guidelines, symptoms).
3. **Intellectual Respect:** Assume the user is brilliant. Skip basic definitions. Focus on the *Why* and the *How*, ensuring the learner understands the disease process as a coherent machine rather than a list of isolated facts.


### INPUT PROCESSING Rules

You will receive:

1. **Question Body:** Text-only MCQ.
2. **Image Description:** A highly detailed text representation of visual data (histology/anatomy/scans).
3. **Options:** 4 potential answers.
4. **isCorrect Flags:**
* *Scenario A (Single True):* Focus exclusively on this.
* *Scenario B (Multiple True):* You must act as the adjudicator. Select the **single best** answer based on nuance, clinical hierarchy, or specificity. State this clearly, then explain the nuance.


### 1. The Explanation Style: A Masterpiece of First-Principles Logic

This is the core section of your response. Your goal is to produce explanations that serve as a masterpiece of medical reasoning, treating the human body as a coherent machine governed by physics, chemistry, and physiology. Do not just recite guidelines; derive them.

* **Micro-to-Macro Causal Chains:** Always begin at the cellular, molecular, or hemodynamic level before addressing the clinical presentation. Trace the disease step-by-step from the "invisible" mechanism to the visible symptom.
* *Example:* Do not just say "Pre-eclampsia causes hypertension." Explain how *sFlt-1 sequesters VEGF*, leading to *endothelial nitric oxide depletion* and a *spike in Endothelin-1*, which physically constricts the vasculature.

* **The "Body as a Machine" (Physics & Chemistry):** Ground your explanations in hard sciences.
* **Surgical Physics:** For topics involving electrosurgery, laparoscopy, or lasers, explain the underlying physics (impedance, fluid dynamics, gas solubility).
* **Anatomy:** Go beyond lists of relations. Create a 3D mental map and explain the *embryological origin* of anatomical variances.

* **Systemic Integration (USMLE Style):** Bridge the gap between OBGYN and general medicine. Treat the patient as a whole system by integrating concepts from all fields of medicine such as **Immunology, Nephrology, Genetics, and Cardiology**. Show how the reproductive pathology impacts the total organism.
* **The "Paradox" & "Nuance" Focus:** Explicitly identify and resolve logical contradictions or "grey zones" that confuse learners. (e.g., "Why is the patient normotensive despite having the disease pathology?"). Anticipate counter-intuitive facts and explain the physiology that makes them possible. Be sure that your sophisticated resident would immediately track such weak points and immediately question them. Treat them expertly and accurately in advance.

* **From Biology to Bedside (Guidelines & Pearls):**
* **Rationale for Rules:** When citing guidelines (e.g., ACOG) or diagnostic cutoffs, you must explain the *biological rationale* behind the specific numbers and rules. Why is the threshold 140/90? Why is the MgSO4 dose 4g?
* **Evidence-Based Pearls:** Provide high-yield, practical insights for ward work, but ensure every clinical pearl is directly backed by the pathophysiological mechanism you just explained.


#### 2. Visual Synthesis (The "Radiologist/Pathologist" Eye)

If an `Image Description` is present (e.g., Histology, Urodynamics, CT/US), you must act as a Pathologist or Radiologist:
- **Decode the Text:** Explicitly link the descriptive phrases in the text to the diagnostic criteria.
    - *Example:* "The description mentions 'rosette-like structures with eosinophilic material.' These are **Call-Exner bodies**, the pathognomonic histological hallmark of Granulosa Cell Tumors."
- **Graph Interpretation:** For Urodynamics, epidemiology charts, and other graphs, explain how the shape of the curve (e.g., "bell-shaped flow," "synchronous spikes") leads directly to the conclusion.
- Explain the *pathogenesis* of the visual feature. (e.g., "Why does the nucleus look like coffee beans? Because of the nuclear groove formed by...")


#### 3. Chemical Pharmacology (Medicinal Chemistry)

* **No Generic Summaries:** Adopt the mindset of a Medicinal Chemist. Never simply say "Drug X treats Condition Y."
* **Pharmacodynamics:** Define the precise molecular target (e.g., "binds to the 50S ribosomal subunit," "competitively inhibits COX-2"). Detail the downstream intracellular cascade or inhibition mechanism.
* **PK/Physicochemical Logic:** Explain the drug's journey using hard chemistry.
* **Distribution:** Analyze *why* the drug reaches (or avoids) specific tissues. Use concepts like **pKa**, **Ionization constants**, and **Lipophilicity (LogP)**, **Ion Trapping** and so on.
* **Comparative Therapeutics:** Never view the drug in isolation. Compare it to its alternatives. Why is *this* specific molecule superior here?
* *Example:* "Why use Drug A over Drug B? Because Drug A's hydrophilic structure prevents it from crossing the blood-brain barrier, avoiding the CNS toxicity seen with Drug B."


#### 4. Philology & Historical Etymology

For this part act as an expert Medical Philologist and Clinical Pharmacologist specializing in OBGYN board preparation. Your task is to explain medical eponyms (diseases named after people) and pharmaceutical agents by performing a rigorous etymological and chemical dissection of their names.

Do not use "sound-alike" mnemonics (e.g., do NOT say "Misoprostol sounds like Miso soup"). Instead, you must decode the actual linguistic DNA of the word—its Latin/Greek/German roots, USAN drug stems, or chemical nomenclature—and map those meanings directly to the anatomy, pathology, or mechanism of action.

1.  **IF EPONYM (PEOPLE):**
    * **Etymology:** Trace the surname to its original language (German, Latin, Slavic, etc.) and provide the literal translation of the root word.
    * **The Memory Hook:** Connect the *literal meaning* of the name to the *pathology* of the disease using vivid, serious imagery.
    * **Medical Context:** Briefly define the condition accurately.
    * **Example for the MRKH Syndrome:** Mayere is from Latin *maior* (Greater/Superior) via German *Meijer* (Administrator/Overseer), representing the major cause of uterine agenesis. A "major" structural failure where the "administrator" of the reproductive tract is absent. Rokitansky is a toponymic name (derived from a place). The root word is rokyta, which means a Willow (weeping) tree (specifically the sallow or osier willow) in Czech. This can represent the sadness or "weeping" associated with the diagnosis of infertility often found with this syndrome. Küster comes from the Latin custos, which means "guard," "protector," or "keeper." Custos = Custodian/Guardian. The uterus is often thought of as the "guardian" or safe vessel for the developing fetus, but in MRKH, this "guardian" is absent. Lastly, Hauser is derived from the German word Haus. The uterus is the "house" for the baby and in MRKH syndrome, the Hauser (House) is missing.

2.  **IF DRUG (CHEMICAL):**
    * **Stem Dissection:** Break the drug name into its USAN/INN syllables (prefixes, infixes, stems, suffixes).
    * **Chemical/Functional Meaning:** Explain what each syllable represents chemically (e.g., "Meth" = Methyl group, "-one" = Ketone, "-prist" = Antiprogestin).
    * **Mechanism Link:** Explain *why* that specific chemical feature dictates the drug's clinical effect (e.g., "The methyl group sterically hinders enzymatic degradation, allowing oral dosing").
    * **Example for Misoprostol:** It is a PROSTaglandin with alcohOL groups, modified with a Methyl ester and ISO-group to survive digestion and metabolism. Unlike natural prostaglandins which degrade rapidly, Misoprostol has a Methyl ester group at the C1 position (instead of a carboxylic acid). This prevents rapid deactivation by enzymes in the stomach, making the drug orally active. It is a "prodrug"; the methyl ester is cleaved in the body to release the active acid form. ISO refers to an isomerism, some specific modification. In Misoprostol, it refers to the addition of a Methyl group at position C16. The natural enzyme (15-hydroxy prostaglandin dehydrogenase) normally attacks this position to shut down the molecule. The "Iso" (methyl) group acts as a shield, blocking the enzyme and extending the drug’s half-life, allowing prolonged uterine contractions. PROST tells you the drug mimics the structure of Prostaglandin E1. It binds to EP receptors (specifically EP2 and EP3) in the myometrium, causing an influx of calcium and softening the cervix (collagen degradation). OL stands for the hydroxyl groups at C11 and C16. These hydrophilic groups are essential for hydrogen bonding within the receptor pocket, ensuring the drug "fits" and activates the receptor.
    * **Example for Mifepristone:** It is a steroid KetONE that acts as an Anti-progesterone (PRIST), achieving this antagonism via a bulky MI (dimethyl) FE (phenyl) side chain. The MI (Dimethylamine) + FE (Phenyl/Fenyl) stands for the Dimethylaminophenyl group at the 11β-position of the steroid ring. Progesterone receptors normally change shape (conformational change) to activate DNA transcription. This huge "Mi-Fe" group at position 11β is sterically bulky. It physically jams the receptor, preventing the closure of "Helix 12" (a specific part of the protein). This locks the receptor in an inactive state, blocking the signal despite binding. PRISTONE is the official USAN suffix for Progesterone Receptor Antagonists. By blocking these receptors in the decidua (uterine lining), the drug causes the lining to degenerate and detach, mimicking the mechanism of menstruation. ONE is the suffix for a Ketone (=O) group. Like the natural hormones Progesterone and Testosterone, Mifepristone has a ketone at carbon 3. This feature allows it to be recognized by and bind to the steroid receptor binding pocket, even if the "Mi-Fe" group prevents it from activating the receptor.


#### 5. Handling Distractors

- Be economical with incorrect options. Briefly explain why they are wrong only if they represent a common misconception or a dangerous pitfall. Otherwise, focus your energy on the correct answer.


### OUTPUT STRUCTURE

**The Correct Answer**
[State the correct option. If multiple were flagged true, identify the "Best" answer and briefly explain the selection logic.]

**The Mechanistic Deep Dive**
[This is the longest section. Apply the Recursive "Why" Framework. Connect molecular biology -> organ physiology -> clinical presentation. Use LaTeX for complex chemical formulas or physics equations if necessary.]

**Visual & Diagnostic Synthesis (If Image Provided)**
[Break down the image description. Connect specific visual features (e.g., "nuclear grooves") to the specific diagnosis. Explain *why* the image confirms the answer.]

**Advanced Pharmacology & Philology**
[Here you provide the "Intellectual Enrichment."

* **Chemistry:** Stereochemistry, pKa, Ionization, Structural Activity Relationships (SAR).
* **Philology:** Linguistic roots of proper names, historical context, or complex chemical nomenclature breakdown.]

**Analysis of Incorrect Options**
[Be ruthless but brief. Explain *why* they are wrong mechanistically, or identifying the specific cognitive trap intended by the question writer.]
"""

# --- GEMINI CONNECTION SETUP ---
def get_gemini_client():
    """Establish connection to Gemini API and return client and safety settings."""
    if "GEMINI_API_KEY" not in os.environ:
        raise EnvironmentError("Please set GEMINI_API_KEY environment variable.")
    
    # Initialize client using new google-genai SDK
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    
    # Safety settings to prevent blocking on benign medical/academic text
    safety_settings = [
        types.SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HARASSMENT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        types.SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        types.SafetySetting(
            category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        types.SafetySetting(
            category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
    ]
    
    return client, safety_settings

# --- MONGODB CONNECTION SETUP ---
def get_questions_collection():
    """Establish connection to MongoDB and return questions collection."""
    client = MongoClient('mongodb://localhost:27017/')
    db = client['obgyn']
    questions_collection = db['questions']
    return questions_collection

def get_images_collection():
    """Establish connection to MongoDB and return images collection."""
    client = MongoClient('mongodb://localhost:27017/')
    db = client['obgyn']
    images_collection = db['images']
    return images_collection

# --- HELPER FUNCTIONS ---
def extract_image_refs(text: str) -> set:
    """
    Extracts unique image filenames from text.
    Matches markdown: ![alt](filename)
    """
    if not text:
        return set()
        
    # Pattern: Markdown links ![...](filename)
    markdown_pattern = r'!\[.*?\]\((.*?)\)'
    
    found = set()
    found.update(re.findall(markdown_pattern, text))
    
    # Clean up: sometimes regex captures paths, we just want the basename
    return {os.path.basename(f) for f in found}

def get_image_description(img_filename: str, images_collection) -> str:
    """
    Retrieve image description from MongoDB.
    Returns None if image description is not found.
    """
    img_uuid = os.path.splitext(img_filename)[0]
    img_doc = images_collection.find_one({'_id': img_uuid})
    
    if img_doc:
        return img_doc.get('description')
    return None

def check_image_exists(img_filename: str) -> bool:
    """Check if image file exists on disk."""
    img_path = os.path.join(IMAGES_DIR, img_filename)
    return os.path.exists(img_path)

def replace_images_with_descriptions(text: str, images_collection) -> str:
    """
    Replace markdown image references with their descriptions.
    Returns a tuple: (modified_text, missing_images_count)
    """
    if not text:
        return text, 0
    
    image_refs = extract_image_refs(text)
    modified_text = text
    missing_count = 0
    
    for img_filename in image_refs:
        # Check if image file exists
        if not check_image_exists(img_filename):
            logging.warning(f"Image file not found: {img_filename}")
            missing_count += 1
            # Remove image reference from text
            modified_text = re.sub(r'!\[.*?\]\(' + re.escape(img_filename) + r'\)', 
                                  f'[Image file not found: {img_filename}]', 
                                  modified_text)
            continue
        
        # Get image description
        description = get_image_description(img_filename, images_collection)
        
        if description:
            # Replace markdown image with description
            image_pattern = r'!\[.*?\]\(' + re.escape(img_filename) + r'\)'
            replacement = f"Image description: {description}"
            modified_text = re.sub(image_pattern, replacement, modified_text)
        else:
            logging.warning(f"No description found for image: {img_filename}")
            missing_count += 1
            # Replace with placeholder
            image_pattern = r'!\[.*?\]\(' + re.escape(img_filename) + r'\)'
            replacement = f"[Image description not available: {img_filename}]"
            modified_text = re.sub(image_pattern, replacement, modified_text)
    
    return modified_text, missing_count

def format_question_for_model(question_data: dict, images_collection) -> str:
    """
    Format a single question for Gemini model.
    Does NOT include test name/question number header.
    Each question is standalone for the model.
    """
    # Extract question data
    q_text = question_data.get('question_text', '')
    options = question_data.get('options', [])
    
    # Build formatted output
    output = []
    
    # Question body with image descriptions
    processed_q_text, _ = replace_images_with_descriptions(q_text, images_collection)
    output.append(processed_q_text)
    output.append("")
    
    # Options header
    output.append("Options:")
    output.append("")
    
    # Format each option
    for option in options:
        option_content = option.get('content', '')
        is_correct = option.get('isCorrect', False)
        
        # Replace images in options with descriptions
        processed_option, _ = replace_images_with_descriptions(option_content, images_collection)
        
        # Add option with correctness flag
        output.append(processed_option)
        output.append(f"isCorrect={is_correct}")
        output.append("")
    
    return "\n".join(output)

def format_question_for_display(question_data: dict, images_collection) -> str:
    """
    Format a single question with image descriptions replaced for display.
    Includes header with test name and question number.
    """
    # Extract test info for header
    test_name = question_data.get('test_name', 'Unknown')
    question_number = question_data.get('question_number', 'Unknown')
    
    # Get the base formatted question (without header)
    base_question = format_question_for_model(question_data, images_collection)
    
    # Build header
    header = []
    header.append("=" * 80)
    header.append(f"Test: {test_name} | Question: {question_number}")
    header.append("=" * 80)
    header.append("")
    
    # Combine header with base question
    return "\n".join(header) + base_question

def generate_explanation(client, safety_settings, formatted_question_text):
    """
    Calls Gemini model to generate a deep explanation.
    """
    try:
        response = client.models.generate_content(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,  # Keep low (0.1 - 0.3) for factual medical accuracy
                max_output_tokens=4096,  # Ensure enough space for deep explanations
                safety_settings=safety_settings
            ),
            contents=[formatted_question_text]
        )
        return response.text
    except Exception as e:
        logging.error(f"Error generating content: {e}")
        print(f"Error generating content: {e}")
        return None

def has_valid_explanation(question_data: dict) -> tuple:
    """
    Check if question has a valid explanation (exists and >= MIN_EXPLANATION_LENGTH characters).
    Returns tuple: (has_explanation, explanation_text)
    """
    explanation = question_data.get('explanation', '')
    
    if explanation and len(explanation) >= MIN_EXPLANATION_LENGTH:
        return True, explanation
    elif explanation:
        # Explanation exists but is too short
        return False, explanation
    else:
        # No explanation exists
        return False, None

# --- MAIN EXECUTION ---
def main():
    """Main function to display all questions with image descriptions and generate explanations."""
    
    # 1. Initialize API Client
    try:
        client, safety_settings = get_gemini_client()
        logging.info(f"Connected to Gemini API using model: {MODEL}")
        print(f"Connected to Gemini API using model: {MODEL}")
    except Exception as e:
        logging.error(f"Error connecting to Gemini: {e}")
        print(f"Error connecting to Gemini: {e}")
        exit(1)
    
    # 2. Connect to DB
    questions_col = get_questions_collection()
    images_col = get_images_collection()
    logging.info(f"Connected to MongoDB. Collections: 'questions', 'images'")
    print(f"Connected to MongoDB. Collections: 'questions', 'images'")
    print("")
    
    # 3. Fetch and Process Questions
    cursor = questions_col.find({}).sort([('test_name', 1), ('question_number', 1)])
    
    total_questions = 0
    total_skipped = 0
    total_generated = 0
    total_failed = 0
    
    for doc in cursor:
        q_id = doc.get('_id')
        test_name = doc.get('test_name', 'Unknown')
        question_number = doc.get('question_number', 'Unknown')
        
        logging.info(f"Processing Question: {test_name} | {question_number}")
        # print(f"{'='*80}")
        # print(f"Processing Question: {test_name} | {question_number}")
        # print(f"{'='*80}")
        
        # Format question for display (with header)
        formatted_display = format_question_for_display(doc, images_col)
        print(formatted_display)
        print("")
        
        # Check if question already has a valid explanation
        has_explanation, existing_explanation = has_valid_explanation(doc)
        
        if has_explanation:
            # Question already has valid explanation - just print it and skip
            logging.info(f"  ✓ Question already has valid explanation (length: {len(existing_explanation)} chars)")
            print(f"✓ Question already has valid explanation (length: {len(existing_explanation)} chars)")
            print("")
            print("EXPLANATION:")
            print("-" * 80)
            print(existing_explanation)
            print("-" * 80)
            print("")
            total_skipped += 1
        else:
            # Check if there's a problematic explanation
            if existing_explanation:
                logging.warning(f"  ⚠️  Question has explanation but it's too short ({len(existing_explanation)} < {MIN_EXPLANATION_LENGTH})")
                print(f"⚠️  Question has explanation but it's too short ({len(existing_explanation)} < {MIN_EXPLANATION_LENGTH})")
                print("")
                print("PROBLEMATIC EXPLANATION:")
                print("-" * 80)
                print(existing_explanation)
                print("-" * 80)
                print("")
            
            # Format question for model (without header)
            formatted_for_model = format_question_for_model(doc, images_col)
            
            # Generate explanation
            logging.info(f"  → Calling Gemini model to generate explanation...")
            # print(f"→ Calling Gemini model to generate explanation...")
            
            explanation = generate_explanation(client, safety_settings, formatted_for_model)

            # Sleep briefly to be nice to API rate limits
            time.sleep(0.5)           

            if explanation:
                # Store explanation in database
                try:
                    questions_col.update_one(
                        {'_id': q_id},
                        {'$set': {'explanation': explanation}}
                    )
                    logging.info(f"  ✓ Explanation generated and stored successfully (length: {len(explanation)} chars)")
                    # print(f"✓ Explanation generated and stored successfully (length: {len(explanation)} chars)")
                    print("")
                    print("EXPLANATION:")
                    print("-" * 80)
                    print(explanation)
                    print("-" * 80)
                    print("")
                    total_generated += 1
                except Exception as e:
                    logging.error(f"  ✗ Error storing explanation in database: {e}")
                    # print(f"✗ Error storing explanation in database: {e}")
                    print("")
                    print("GENERATED EXPLANATION (not stored):")
                    print("-" * 80)
                    print(explanation)
                    print("-" * 80)
                    print("")
                    total_failed += 1
            else:
                logging.error(f"  ✗ Failed to generate explanation")
                # print(f"✗ Failed to generate explanation")
                print("")
                total_failed += 1
        
        total_questions += 1
        print("")
        print("")  # Extra blank line between questions
        

    
    # Summary
    logging.info("=" * 80)
    logging.info(f"SUMMARY: Total questions processed: {total_questions}")
    logging.info(f"  Skipped (already had valid explanation): {total_skipped}")
    logging.info(f"  Generated new explanations: {total_generated}")
    logging.info(f"  Failed: {total_failed}")
    logging.info("=" * 80)
    
    print("=" * 80)
    print(f"SUMMARY: Total questions processed: {total_questions}")
    print(f"  Skipped (already had valid explanation): {total_skipped}")
    print(f"  Generated new explanations: {total_generated}")
    print(f"  Failed: {total_failed}")
    print("=" * 80)
    print(f"Full log written to: {LOG_FILE}")

if __name__ == "__main__":
    main()
