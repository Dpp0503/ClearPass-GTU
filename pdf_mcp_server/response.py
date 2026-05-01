import requests
import pdfplumber as pp

url = "https://gtu.ac.in/uploads/W2022/BE/3160714.pdf"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
    'Accept': 'application/pdf'
}
response = requests.get(url, headers=headers)
if(response.status_code == 404):
    print(f"{url} not found")
else:
    with open("3160714.pdf", "wb") as f:
        f.write(response.content)
    with pp.open("3160714.pdf") as pdf:
        for page in pdf.pages:
            print(page.extract_text())
    