import requests
import pdfplumber as pp
import os
import sys

raw_subjects = input("Enter subject code(s) comma-separated (e.g., 3160714): ")
subject_codes = [s.strip() for s in raw_subjects.split(',') if s.strip()]

raw_years = input("Enter target sessions/years comma-separated (e.g., W2022, S2022, W2023): ")
year = [y.strip() for y in raw_years.split(',') if y.strip()]

if not subject_codes or not year:
    print("Error: Subject code and years are required.")
    sys.exit(1)
urls = []
headers = {
     'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
    'Accept': 'application/pdf'
}


directory = "pdf_mcp_server/papers"
os.makedirs(directory, exist_ok=True)

for subject_code in subject_codes:
    for y in year:
        url = f"https://gtu.ac.in/uploads/{y}/BE/{subject_code}.pdf"
        urls.append(url)

for url in urls:
    response = requests.get(url, headers=headers)
    if(response.status_code != 200):
        print(f"Failed: {url} ({response.status_code})")
    else:
        with open(f"{directory}/{url.split('/')[-3]}_{url.split('/')[-1]}", "wb") as f:
            f.write(response.content)

