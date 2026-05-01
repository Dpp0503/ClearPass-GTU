import time
import random
import pdfplumber as pp
from playwright.sync_api import sync_playwright

# --- CONFIGURATION ---
INPUT_FILE = "grouped_questions.txt"
AUTH_STATE = "D:/auth/auth.json"

import sys

def create_study_guide():
    subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code being processed (e.g. 3160714): ").strip()
    if not subject_code:
        print("Error: Subject code is required.")
        return
        
    INPUT_FILE = f"pdf_mcp_server/grouped_questions/{subject_code}_grouped_questions.txt"
    OUTPUT_FILE = f"{subject_code}_Master_Guide.md"
    SYLLABUS_FILE = f"pdf_mcp_server/syllabus/{subject_code}_syllabus.pdf"
    # 1. Load your university questions
    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            questions = [q.strip() for q in f.readlines() if q.strip()]
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found.")
        return

    # 2. Load optional syllabus PDF
    syllabus_text = ""
    try:
        with pp.open(SYLLABUS_FILE) as pdf:
            extracted = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted.append(text)
            syllabus_text = "\n".join(extracted).strip()
            print(f"Successfully loaded {SYLLABUS_FILE} as context.")
    except FileNotFoundError:
        print(f"No syllabus found at {SYLLABUS_FILE}. Proceeding without context.")

    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(
            headless=False, 
            channel="chrome", 
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        context = browser.new_context(
            storage_state=AUTH_STATE,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            permissions=["clipboard-read", "clipboard-write"]
        )
        
        page = context.new_page()
        page.goto("https://gemini.google.com/app")
        
        # Selectors
        input_selector = '.ql-editor[contenteditable="true"]'
        stop_btn_selector = 'button[aria-label="Stop response"]'
        
        try:
            page.wait_for_selector(input_selector, timeout=60000)
        except:
            print("Timeout: Could not find the input box. Check your auth.json session.")
            return

        # --- UPLOAD SYLLABUS FIRST ---
        if syllabus_text:
            print(f"Uploading syllabus ({len(syllabus_text)} characters)...")
            syllabus_msg = f"Here is the syllabus and reference material for my subject. Please acknowledge receipt. Do NOT answer any questions yet.\n\nSYLLABUS:\n{syllabus_text}"
            page.click(input_selector)
            page.fill(input_selector, syllabus_msg)
            time.sleep(1)
            page.keyboard.press("Enter")
            
            print("  Waiting for AI to acknowledge syllabus...")
            try:
                page.wait_for_selector(stop_btn_selector, state="visible", timeout=60000)
                page.wait_for_selector(stop_btn_selector, state="hidden", timeout=120000)
                time.sleep(3)
                print("  Syllabus acknowledged!")
            except Exception as e:
                print("  Warning: Did not get clean acknowledgement:", e)

        total_q = len(questions)
        for i, q in enumerate(questions):
            print(f"\n[{i+1}/{total_q}] Processing Question: {q[:50]}...")
            
            # --- FORMULATE PROMPT WITH OPTIONAL SYLLABUS ---
            if syllabus_text:
                current_prompt = f"""Based on the Gujarat Technological University (GTU) syllabus and the previously provided reference materials/books, answer the following question in a highly detailed and structured manner:

Question: {q}

Instructions:

Provide a comprehensive, in-depth explanation covering all relevant concepts from the GTU syllabus.
The answer must include a minimum of 14 well-explained points, but expand as much as necessary for completeness (no upper limit).
Each point should be clearly elaborated (3–6 lines minimum per point) with proper technical explanation.
Include definitions, key concepts, formulas, diagrams (if applicable), and examples wherever relevant.
Use standard textbook terminology as used in GTU reference books.
Structure the answer in a clean academic format:
Introduction
Detailed Points / Explanation
Diagrams / Formulas (if needed)
Conclusion / Summary
Highlight important keywords and technical terms.
Ensure the answer is suitable for maximum marks in GTU examinations.
Avoid vague or generic explanations — focus on depth, clarity, and technical accuracy.
If applicable, relate the answer to real-world applications or engineering practices.

Deliver the answer in a neat, exam-ready format: {q}"""
            else:
                current_prompt = f"Answer this university exam question concisely and accurately: {q}"
            # --- ATTEMPT TO SEND WITH VERIFICATION ---
            sent_successfully = False
            for attempt in range(3):
                # Clear box and type
                page.click(input_selector)
                page.keyboard.press("Control+A")
                page.keyboard.press("Backspace")
                page.fill(input_selector, current_prompt)
                time.sleep(1)
                page.keyboard.press("Enter")
                
                # Check if it "took": Wait for either the box to clear OR the Stop button to appear
                time.sleep(3)
                is_empty = page.locator(input_selector).inner_text().strip() == ""
                stop_visible = page.locator(stop_btn_selector).is_visible()
                
                if is_empty or stop_visible:
                    sent_successfully = True
                    break
                else:
                    print(f"  Retry {attempt+1}: Text still in box, resending...")

            if not sent_successfully:
                print(f"  Skipping question {i+1} - could not verify send.")
                continue

            # --- DYNAMIC WAITING FOR RESPONSE ---
            print("  Waiting for AI to finish typing...")
            try:
                # Wait for 'Stop response' to appear then disappear
                page.wait_for_selector(stop_btn_selector, state="visible", timeout=60000)
                page.wait_for_selector(stop_btn_selector, state="hidden", timeout=60000)
                
                # Wait for the Copy button to confirm the UI is interactive
                page.get_by_label("Copy").last.wait_for(state="visible", timeout=60000)
                
                # Small pause for text formatting to settle
                time.sleep(1)
                
                # Extract the latest answer using the Copy button to preserve Markdown
                page.get_by_label("Copy").last.click()
                time.sleep(0.5)
                answer = page.evaluate("navigator.clipboard.readText()")

                # --- SAVE TO GUIDE ---
                with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                    f.write(f"## Question {i+1}\n\n**{q}**\n\n")
                    f.write(f"{answer}\n\n")
                    f.write("---\n\n")
                
                print(f"  Done! Saved to {OUTPUT_FILE}")

            except Exception as e:
                print(f"  Error capturing answer: {e}")
                continue

            # Random cooldown to keep the account safe
            time.sleep(random.uniform(4, 8))

        print("\nAll tasks complete. Closing browser.")
        browser.close()

if __name__ == "__main__":
    create_study_guide()