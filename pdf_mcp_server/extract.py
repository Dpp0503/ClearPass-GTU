import pdfplumber as pp
import os
import sys

subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code to extract (e.g. 3160714): ").strip()
if not subject_code:
    print("Subject code is required.")
    exit(1)

directory = "pdf_mcp_server/papers"
exam_papers = ""

for filename in os.listdir(directory):
    if filename.endswith(".pdf") and subject_code in filename:
        print(f"Extracting from: {filename}")
        with pp.open(f"{directory}/{filename}") as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    exam_papers += text + "\n"

output_dir = "pdf_mcp_server/exam_papers"
os.makedirs(output_dir, exist_ok=True)
with open(f"{output_dir}/{subject_code}_exam_papers.txt", "w", encoding="utf-8") as f:
    f.write(exam_papers)