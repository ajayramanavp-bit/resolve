"""Write a flow out as a Pytest test that fails while the bug exists."""


def generate_test(steps):
    lines = [
        "import os",
        "",
        "from playwright.sync_api import expect, sync_playwright",
        "",
        "",
        "def test_reported_bug():",
        "    with sync_playwright() as p:",
        "        browser = p.chromium.launch()",
        "        page = browser.new_page()",
    ]
    for step in steps:
        kind = step["type"]
        # repr() keeps values from the uploaded file as data, never as code.
        target = f"page.locator({step.get('selector', '')!r}).first"
        if kind == "navigate":
            lines.append(f"        page.goto({step['url']!r})")
        elif kind == "press":
            lines.append(f"        page.keyboard.press({step['key']!r})")
        elif kind == "click":
            lines.append(f"        {target}.click()")
        elif kind == "change":
            value = 'os.environ["RESOLVE_TEST_PASSWORD"]' if step["secret"] else repr(step["value"])
            lines.append(f"        {target}.fill({value})")
        elif step["text"] is None:
            lines.append(f"        expect({target}).to_be_visible()")
        else:
            lines.append(f"        expect({target}).to_have_text({step['text']!r})")
    lines.append("        browser.close()")
    return "\n".join(lines) + "\n"
