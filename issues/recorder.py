"""Turn a Chrome DevTools Recorder JSON file into simple, safe steps."""
import json
from urllib.parse import urlsplit

from django.conf import settings

MAX_STEPS = 50
MAX_FILE_BYTES = 200_000
KEYS = {"Enter", "Tab", "Escape"}


class FlowError(ValueError):
    """The uploaded flow cannot be used. The message is shown to the user."""


def is_allowed(url):
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}" in settings.RESOLVE_ALLOWED_ORIGINS


def pick_selector(selectors):
    """Recorder gives several selectors per element. Prefer CSS, then XPath, then text."""
    found = {}
    for chain in selectors or []:
        if isinstance(chain, str):
            chain = [chain]
        if len(chain) != 1:
            continue  # nested (shadow DOM) chains are not supported
        value = chain[0]
        if value.startswith("aria/"):
            continue
        if value.startswith("xpath/"):
            found.setdefault("xpath", "xpath=" + value[len("xpath/"):])
        elif value.startswith("text/"):
            found.setdefault("text", "text=" + value[len("text/"):])
        elif value.startswith("pierce/"):
            found.setdefault("css", value[len("pierce/"):])
        else:
            found.setdefault("css", value)
    for kind in ("css", "xpath", "text"):
        if kind in found:
            return found[kind]
    raise FlowError("A step has no supported selector.")


def expected_text(step):
    properties = step.get("properties") or {}
    for key in ("innerText", ".innerText", "textContent", ".textContent"):
        if key in properties:
            return str(properties[key])
    return None


def parse_flow(raw):
    try:
        steps = json.loads(raw)["steps"]
    except (ValueError, KeyError, TypeError):
        raise FlowError("This is not a Chrome Recorder JSON file.")
    if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_STEPS:
        raise FlowError(f"A flow needs 1 to {MAX_STEPS} steps.")

    parsed = []
    try:
        for step in steps:
            kind = step["type"]
            if kind in ("setViewport", "keyUp"):
                continue
            if kind == "navigate":
                if not is_allowed(step["url"]):
                    raise FlowError(f"Address not allowed: {step['url']}")
                parsed.append({"type": "navigate", "url": step["url"]})
            elif kind == "keyDown":
                if step["key"] not in KEYS:
                    raise FlowError(f"Unsupported key: {step['key']}")
                parsed.append({"type": "press", "key": step["key"]})
            elif kind in ("click", "change", "waitForElement"):
                selector = pick_selector(step.get("selectors"))
                item = {"type": kind, "selector": selector}
                if kind == "change":
                    # Passwords are never stored; they are read from the server's environment.
                    secret = "password" in json.dumps(step.get("selectors")).lower()
                    item["secret"] = secret
                    item["value"] = "" if secret else str(step["value"])
                if kind == "waitForElement":
                    item["text"] = expected_text(step)
                parsed.append(item)
            else:
                raise FlowError(f"Unsupported step type: {kind}")
    except (KeyError, TypeError, AttributeError):
        raise FlowError("A step is missing required information.")

    if not parsed or parsed[0]["type"] != "navigate":
        raise FlowError("The flow must start by opening a page.")
    if parsed[-1]["type"] != "waitForElement":
        raise FlowError(
            "End the recording with 'Add assertion' describing what SHOULD appear."
        )
    return parsed


def describe(step):
    """One plain sentence for a step, shown on the issue page."""
    kind = step["type"]
    if kind == "navigate":
        return f"Open {step['url']}"
    if kind == "press":
        return f"Press {step['key']}"
    if kind == "click":
        return f"Click {step['selector']}"
    if kind == "change":
        value = "(password)" if step["secret"] else f'"{step["value"]}"'
        return f"Enter {value} into {step['selector']}"
    if step["text"] is None:
        return f"Expect {step['selector']} to be visible"
    return f'Expect {step["selector"]} to show "{step["text"]}"'

