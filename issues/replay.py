"""Replay a parsed flow and decide whether the bug was reproduced.

The last step says what SHOULD happen on a working app:
  it does not happen    -> Reproduced
  it happens            -> Not reproduced
  an earlier step fails -> Could not run (this proves nothing about the bug)
"""
import os

from playwright.sync_api import Error, expect, sync_playwright

from .recorder import describe, is_allowed

REPRODUCED = "Reproduced"
NOT_REPRODUCED = "Not reproduced"
COULD_NOT_RUN = "Could not run"
TIMEOUT_MS = 5000


def check(page, step):
    element = page.locator(step["selector"]).first
    if step["text"] is None:
        expect(element).to_be_visible(timeout=TIMEOUT_MS)
    else:
        expect(element).to_have_text(step["text"], timeout=TIMEOUT_MS)


def perform(page, step, password):
    kind = step["type"]
    if kind == "navigate":
        page.goto(step["url"], timeout=TIMEOUT_MS)
    elif kind == "press":
        page.keyboard.press(step["key"])
    elif kind == "waitForElement":
        check(page, step)
    elif kind == "click":
        page.locator(step["selector"]).first.click(timeout=TIMEOUT_MS)
    elif kind == "change":
        value = password if step["secret"] else step["value"]
        element = page.locator(step["selector"]).first
        if element.evaluate("e => e.tagName", timeout=TIMEOUT_MS) == "SELECT":
            element.select_option(value, timeout=TIMEOUT_MS)
        else:
            element.fill(value, timeout=TIMEOUT_MS)


def actual_value(page, step):
    """What the page really showed when the final check failed."""
    element = page.locator(step["selector"]).first
    if step["text"] is None:
        return "the element never appeared"
    if element.count() == 0:
        return "the element was missing"
    return f'found "{element.inner_text().strip()}"'


def block_outside_pages(route):
    request = route.request
    if request.is_navigation_request() and not is_allowed(request.url):
        route.abort()
    else:
        route.continue_()


def run_flow(steps, evidence_dir):
    """Return (verdict, details, step_results). Saves screenshot.png and trace.zip."""
    report = [{"text": describe(step), "status": "skipped"} for step in steps]
    password = os.environ.get("RESOLVE_TEST_PASSWORD", "")
    if not password and any(s.get("secret") for s in steps):
        return COULD_NOT_RUN, "Set RESOLVE_TEST_PASSWORD before replaying this flow.", report

    evidence_dir.mkdir(parents=True, exist_ok=True)
    for name in ("screenshot.png", "trace.zip"):
        (evidence_dir / name).unlink(missing_ok=True)

    problems = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                context = browser.new_context(viewport={"width": 1000, "height": 650})
                context.tracing.start(screenshots=True, snapshots=True)
                context.route("**/*", block_outside_pages)
                page = context.new_page()
                page.on("pageerror", lambda e: problems.append(f"Page error: {e}"))
                page.on("console", lambda m: m.type == "error"
                        and problems.append(f"Console: {m.text}"))
                page.on("requestfailed", lambda r: problems.append(
                    f"Request failed: {r.method} {r.url}"))
                page.on("response", lambda r: r.status >= 400
                        and problems.append(f"HTTP {r.status}: {r.url}"))

                verdict, details = NOT_REPRODUCED, "The expected result appeared."
                for number, step in enumerate(steps, start=1):
                    try:
                        perform(page, step, password)
                        report[number - 1]["status"] = "passed"
                    except (AssertionError, Error) as error:
                        report[number - 1]["status"] = "failed"
                        # Only a failed final check counts as the bug.
                        if number == len(steps) and isinstance(error, AssertionError):
                            verdict = REPRODUCED
                            expected = step["text"] or "to be visible"
                            details = f'Expected "{expected}", {actual_value(page, step)}.'
                        else:
                            verdict = COULD_NOT_RUN
                            details = f"Step {number} failed: {str(error).strip().splitlines()[0]}"
                        break

                page.screenshot(path=evidence_dir / "screenshot.png")
                context.tracing.stop(path=evidence_dir / "trace.zip")
            finally:
                browser.close()
    except Error as error:
        return COULD_NOT_RUN, str(error).strip().splitlines()[0], report

    if problems:
        details += "\n" + "\n".join(problems[:20])
    if password:
        details = details.replace(password, "********")
    return verdict, details, report
