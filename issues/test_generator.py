from .automation import EXPECTED


def generate_test(actions):

    lines = [
        "from playwright.sync_api import sync_playwright, expect",
        "",
        "def test_recorded_issue():",
        "    with sync_playwright() as p:",
        "        browser = p.chromium.launch(headless=True)",
        "        try:",
        "            page = browser.new_page()",
        '            page.goto("http://127.0.0.1:8000/demo/")',
    ]

    for action in actions:

        selector, message = EXPECTED[action]

        lines.append(
            f"            page.locator({'#' + action!r}).click(timeout=5000)"
        )

        lines.append(
            f"            expect(page.locator({selector!r})).to_have_text({message!r}, timeout=3000)"
        )

    lines.extend([
        "        finally:",
        "            browser.close()"
    ])

    return "\n".join(lines) + "\n"