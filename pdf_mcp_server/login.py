from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
    headless=False,
    channel="chrome", 
    args=["--disable-blink-features=AutomationControlled"]
)
    context = browser.new_context()
    page = context.new_page()

    page.goto("https://gemini.google.com/app")

    print("Please Login Manually")
    input("Press Enter After Login")

    context.storage_state(path = "D:/auth/auth.json")

    print("Login Saved")
    browser.close()