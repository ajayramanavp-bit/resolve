
# Resolve

### Intelligent Issue Reproduction & Testing Platform

Resolve is a web-based software quality engineering
prototype designed to simplify bug reporting,
issue reproduction, debugging and fix verification.

## Problem Statement

Traditional bug reproduction requires testers and
developers to manually recreate reported issues.
This can increase debugging time and repetitive work.

Resolve combines issue management, browser automation
and text similarity analysis into a unified workflow.

## Key Features

- Bug reporting and persistent database storage
- User action recording and replay
- Automated browser testing using Playwright
- JavaScript error capture
- NLP-based duplicate issue detection
- Automated fix verification
- Downloadable Python test scripts
- Quality engineering dashboard
- Automated application tests using Pytest

## Technology Stack

- Python 3.12
- Django 5.2
- SQLite
- Playwright
- Scikit-learn
- Pytest
- HTML, CSS and JavaScript

## How It Works

1. Submit a bug report.
2. Detect potentially similar existing reports.
3. Record interactions on the testing sandbox.
4. Replay recorded actions using Playwright.
5. Capture failures and JavaScript errors.
6. Retest after a developer applies a fix.
7. Generate reusable automated test scripts.

## Installation

Create a virtual environment:

    python -m venv venv

Activate it on Windows:

    venv\Scripts\activate

Install dependencies:

    python -m pip install -r requirements.txt

Install the testing browser:

    python -m playwright install chromium

Initialize the database:

    python manage.py migrate

Start the application:

    python manage.py runserver

Open http://127.0.0.1:8000/ in your browser.

## Replaying a Chrome Recorder flow

1. In Chrome DevTools, open the Recorder panel and record the steps that show the bug.
2. Use **Add assertion** as the last step to describe what *should* appear.
3. Export the recording as JSON and import it on the issue.
4. Click **Run Flow**.

| Verdict | Meaning |
| --- | --- |
| Reproduced | The expected result did not appear |
| Not reproduced | The expected result appeared |
| Could not run | An earlier step failed, so nothing is proven |

Only addresses in `RESOLVE_ALLOWED_ORIGINS` can be opened (comma-separated).
Password fields are not stored: set `RESOLVE_TEST_PASSWORD` on the server.
Traces can contain typed values, so use test accounts only.

Supported steps: navigate, click, change, Enter/Tab/Escape, waitForElement.
Redirects and in-page requests to other addresses are not restricted, and
there is no login yet, so run Resolve locally only.

## Running Application Tests

    python -m pytest -v

## NLP-Based Similarity Detection

Resolve uses TF-IDF vectorization and cosine
similarity to identify potentially duplicate reports.

The system uses a configurable-in-code similarity
threshold of 40 percent for this prototype.

## Current Scope and Limitations

Resolve is a local development prototype.

Action recording and automated reproduction currently
support Login and Search interactions within a
controlled testing sandbox.

Duplicate detection relies on textual similarity
rather than deep semantic understanding.

## Future Enhancements

- Browser extension for external websites
- Network request and response logging
- Complete automated test execution history
- Screenshot and video evidence
- CI/CD integration
- Semantic duplicate detection
- Multi-user authentication and permissions

## Author

Ajay Ramana
