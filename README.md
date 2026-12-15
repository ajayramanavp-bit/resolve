# Resolve

[![Tests](https://github.com/ajayramanavp-bit/resolve/actions/workflows/tests.yml/badge.svg)](https://github.com/ajayramanavp-bit/resolve/actions/workflows/tests.yml)

**Turn a bug report into proof, and prove the fix.**

Bug reports often say "it doesn't work", and developers spend time trying to
reproduce them. Resolve takes a browser recording of the bug, replays it in a
real browser and shows exactly which step failed. After the fix, the same
recording confirms the bug is gone.

![A confirmed bug with step results and a screenshot](docs/bug-confirmed.png)

## Features

- **Replay real recordings** exported from Chrome DevTools Recorder
- **Step-by-step results** with expected and actual values
- **Evidence** for each run: screenshot, page errors and a Playwright trace
- **Fix verification**: marked verified only if the bug was reproduced first
- **Regression tests**: download the recording as a Pytest test
- **Duplicate hints** using TF-IDF text similarity

## How it works

```mermaid
flowchart LR
    A[Record bug in Chrome] --> B[Import JSON into Resolve]
    B --> C[Replay with Playwright]
    C --> D{Result}
    D -->|Expected result missing| E[Bug confirmed]
    D -->|Expected result shown| F[Not reproduced / Fix verified]
    D -->|An earlier step failed| G[Could not run]
```

## Tech stack

Python 3.12+, Django 5.2, Playwright, scikit-learn, SQLite, Pytest

## Getting started

```bash
git clone https://github.com/ajayramanavp-bit/resolve
cd resolve
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Demo

The project includes a small sample shop with a deliberate bug: the coupon
`SAVE10` does not reduce the total.

1. Open the coupon issue and click **Run in browser**. Result: **Bug confirmed**.
2. In `issues/templates/issues/shop.html`, change `cart-total` to `total` and save.
3. Click **Run again**. Result: **Fix verified**.

## Using your own recording

1. In Chrome DevTools, open **Recorder** and record the steps.
2. Use **Add assertion** as the last step to describe what *should* appear.
3. Export as JSON and import it on the issue.

To test an app at another address, set `RESOLVE_ALLOWED_ORIGINS`
(comma-separated). For password fields, set `RESOLVE_TEST_PASSWORD`.

## Project structure

| File | Purpose |
| --- | --- |
| `issues/recorder.py` | Validates the uploaded recording |
| `issues/replay.py` | Runs each step in a browser and decides the result |
| `issues/export.py` | Writes the Pytest regression test |
| `issues/similarity.py` | Finds likely duplicate reports |
| `issues/views.py` | Handles the web pages and buttons |
| `issues/models.py` | Defines the stored issue data |

## Running the tests

```bash
python -m pytest -v
```

## Limitations

- Designed to run locally; there is no user login yet.
- Supports navigate, click, change, Enter/Tab/Escape and wait-for-element steps.
- Redirects and in-page requests are not limited by the address allow-list.
- Passwords are not stored, but traces can contain typed values. Use test accounts.
- Runs happen inside the web request, so slow flows make the page wait.

## How I built this

I took help from AI (Claude) to build this project. I am learning how the
code works, testing it and improving it step by step.
