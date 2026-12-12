from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("http://127.0.0.1:8000/demo/")
    page.click("#login")

    try:
        expect(page.locator("#result")).to_have_text(
            "Login successful",timeout=3000
        )
        print("TEST PASSED")

    except AssertionError:
        print("TEST FAILED Bug reproduced")
    browser.close()