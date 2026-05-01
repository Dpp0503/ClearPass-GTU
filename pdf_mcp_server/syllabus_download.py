import requests
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')


subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code (e.g. 3160714): ").strip()
if not subject_code:
    print("Subject code is required.")
    sys.exit(1)

url = f"https://s3-ap-southeast-1.amazonaws.com/gtusitecirculars/Syallbus/{subject_code}.pdf"
headers = {
     'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
    'Accept': 'application/pdf'
}

directory = "pdf_mcp_server/syllabus"
os.makedirs(directory, exist_ok=True)

response = requests.get(url, headers=headers)
if os.path.exists(f"{directory}/{subject_code}_syllabus.pdf"):
    print(f"Syllabus already exists for subject code {subject_code}.")
    sys.exit(0)
if response.status_code == 200:
    with open(f"{directory}/{subject_code}_syllabus.pdf", "wb") as f:
        f.write(response.content)
    print(f"Syllabus downloaded successfully for subject code {subject_code}.")
else:
    print(f"Failed to download syllabus for subject code {subject_code}. Status code: {response.status_code}")
