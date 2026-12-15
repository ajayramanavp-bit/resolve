# Resolve

**Turn a bug report into proof, and prove the fix.**

A tester records the bug in Chrome DevTools. Resolve replays it in a real
browser, reports what happened step by step, saves a screenshot and trace,
and exports a regression test. After the developer fixes the code, one click
verifies the fix.

## Try it

    python -m venv venv
    venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
    python -m pip install -r requirements.txt
    python -m playwright install chromium
    python manage.py migrate
    python manage.py seed_demo
    python manage.py runserver

Open http://127.0.0.1:8000/, open the coupon issue and click **Run in browser**.
It reports **Bug confirmed**. Then, in `issues/templates/issues/shop.html`,
change `cart-total` to `total`, save and click **Run again**: **Fix verified**.

## Using your own recording

1. In Chrome DevTools open **Recorder** and record the steps.
2. **Add assertion** as the last step, describing what *should* appear.
3. Export as JSON and import it on the issue.

| Verdict | Meaning |
| --- | --- |
| Reproduced | The expected result did not appear |
| Not reproduced | The expected result appeared |
| Could not run | An earlier step failed, so nothing is proven |

## How it works

`recorder.py` validates the file, `replay.py` drives Playwright,
`export.py` writes the Pytest test, `similarity.py` flags likely duplicates
with TF-IDF text similarity.

## Limitations

- Runs locally; there is no login yet.
- Only addresses in `RESOLVE_ALLOWED_ORIGINS` can be opened. Redirects and
  in-page requests are not restricted.
- Passwords come from `RESOLVE_TEST_PASSWORD`. Traces can contain typed
  values, so use test accounts.
- Runs happen inside the web request, so slow flows make the page wait.

## How I built this

I took help from AI (Claude) to build this project. I am learning how the
code works, testing it and improving it step by step.

## Tests

    python -m pytest -v
