from playwright.sync_api import sync_playwright, expect, Error

EXPECTED = {
    "login": ("#result", "Login successful"),
    "search": ("#search-result", "Search completed")
}


def reproduce_bug(actions=None):

    if not actions:
        return "Error", "No recorded actions to replay."

    errors = []

    try:
        with sync_playwright() as p:

            browser = p.chromium.launch(headless=True)

            try:
                page = browser.new_page()

                page.on("pageerror", lambda error:
                        errors.append(str(error)))

                page.goto("http://127.0.0.1:8000/demo/")

                for action in actions:

                    selector, message = EXPECTED[action]

                    page.locator("#" + action).click(timeout=5000)

                    try:
                        expect(page.locator(selector)).to_have_text(
                            message, timeout=3000
                        )

                    except AssertionError:
                        details = f"{action}: Expected {message}"

                        if errors:
                            details += "\nJavaScript Errors:\n"
                            details += "\n".join(errors)

                        return "Failed", details

                if errors:
                    return "Failed", "\n".join(errors)

                return "Passed", "All recorded actions passed."

            finally:
                browser.close()

    except Error as error:
        return "Error", str(error)