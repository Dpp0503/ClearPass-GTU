import sys
import re
import os

sys.stdout.reconfigure(encoding='utf-8')



subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code to parse (e.g. 3160714): ").strip()
if not subject_code:
    print("Subject code is required.")
    sys.exit(1)

with open(f"pdf_mcp_server/exam_papers/{subject_code}_exam_papers.txt", "r", encoding="utf-8") as f:
    data = f.read()

# 1. REMOVE THE GIANT HEADER CHUNK
# (?s) tells the regex to let '.' include newlines.
# It matches from "Seat No.:" all the way to "calculators are allowed." and optionally the word "Marks"
data = re.sub(r"(?s)Seat No\.:.*?calculators are allowed\.(?:\s*Marks)?", "", data)
data = re.sub(r"(?s)Enrolment No\..*?calculators are allowed\.(?:\s*Marks)?", "", data)


# 2. REMOVE THE STARS AND PAGE NUMBERS (e.g., ************* 1 )
data = re.sub(r"\*+\s*\d+\s*", "", data)

# 3. SPLIT INTO QUESTIONS
questions = re.split(r"Q\.\s*\d", data)

# Create an empty list to hold our final, completely isolated questions
master_questions_list = []

for q in questions:
    clean_question = " ".join(q.split())
    
    if clean_question: 
        # This Regex splits the string whenever it sees (a), (b), (c), (d), or (e).
        sub_questions = re.split(r"\([a-e]\)", clean_question)
        
        for sub_q in sub_questions:
            sub_q = sub_q.strip() # Remove any leading/trailing blank spaces
            
            if sub_q:
                # 1. Clean "OR" from the end
                final_q = re.sub(r"\s*OR\s*$", "", sub_q)
                # 2. Clean floating single-digit page numbers (like "1" or "2") from the end
                final_q = re.sub(r"\s*\b\d\b\s*$", "", final_q)
                # 3. Clean the 2-digit marks (like "03", "04", "07") from the end
                final_q = re.sub(r"\s*\d{2}\s*$", "", final_q)
                # 4. As a fallback, clean the specific mark numbers (03, 04, 07) if they are stuck anywhere near the end
                final_q = re.sub(r"\s+0[347]\b", "", final_q)
                
                final_q = final_q.strip()
                if final_q:
                    master_questions_list.append(final_q)

# 5. PRINT THE FINAL ISOLATED QUESTIONS
print(f"I successfully extracted {len(master_questions_list)} unique question parts!\n")
for idx, final_q in enumerate(master_questions_list):
    print(f"{idx+1}. {final_q}")

output_dir = "pdf_mcp_server/parsed_questions"
os.makedirs(output_dir, exist_ok=True)
with open(f"{output_dir}/{subject_code}_questions.txt", "w", encoding="utf-8") as f:
    for idx, final_q in enumerate(master_questions_list):
        f.write(f"{idx+1}. {final_q}\n")

