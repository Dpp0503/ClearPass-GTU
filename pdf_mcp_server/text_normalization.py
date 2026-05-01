import re
import sys
import os

subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code (e.g. 3160714): ").strip()
if not subject_code:
    print("Subject code is required.")
    sys.exit(1)

with open(f"pdf_mcp_server/parsed_questions/{subject_code}_questions.txt", "r", encoding="utf-8") as f:
    data = f.read()

question_dict = {}

data = data.split("\n")

for question in data:
    if not question.strip():
        continue
    normalized_key = re.sub(r'[^\w\s]', '', question).lower()
    if(normalized_key in question_dict):
        question_dict[normalized_key]["count"] +=1
    else:
        question_dict[normalized_key] = {
            "original_text": question,
            "count": 1
        }

output_dir = "pdf_mcp_server/normalized_questions"
os.makedirs(output_dir, exist_ok=True)
with open(f"{output_dir}/{subject_code}_normalized_questions.txt", "w", encoding="utf-8") as f:
    for item in question_dict.values():
        if item["count"] >= 1:  
            f.write(f"{item['original_text']}\n")
    