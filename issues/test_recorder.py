import json

import pytest

from .recorder import FlowError, parse_flow
from .replay import COULD_NOT_RUN, NOT_REPRODUCED, REPRODUCED, run_flow


def flow(url, expected="Login successful", button="#login"):
    return json.dumps({"title": "login", "steps": [
        {"type": "setViewport", "width": 800, "height": 600},
        {"type": "navigate", "url": url},
        {"type": "click", "selectors": [["aria/Login"], [button]]},
        {"type": "waitForElement", "selectors": [["#result"]],
         "properties": {"innerText": expected}},
    ]})


def test_parses_recorder_file():
    steps = parse_flow(flow("http://127.0.0.1:8000/demo/"))
    assert [s["type"] for s in steps] == ["navigate", "click", "waitForElement"]
    assert steps[1]["selector"] == "#login"


def test_rejects_address_outside_allow_list():
    with pytest.raises(FlowError, match="not allowed"):
        parse_flow(flow("http://example.com/"))


def test_requires_final_assertion():
    data = json.loads(flow("http://127.0.0.1:8000/demo/"))
    data["steps"].pop()
    with pytest.raises(FlowError, match="assertion"):
        parse_flow(json.dumps(data))


def test_password_is_not_stored():
    data = json.loads(flow("http://127.0.0.1:8000/demo/"))
    data["steps"].insert(2, {"type": "change", "value": "hunter2",
                             "selectors": [["#password"]]})
    assert "hunter2" not in json.dumps(parse_flow(json.dumps(data)))


@pytest.mark.parametrize("kwargs, verdict", [
    ({}, NOT_REPRODUCED),
    ({"expected": "Welcome, Ajay"}, REPRODUCED),
    ({"button": "#missing"}, COULD_NOT_RUN),
])
def test_verdicts_in_a_real_browser(live_server, settings, tmp_path, kwargs, verdict):
    settings.RESOLVE_ALLOWED_ORIGINS = [live_server.url]
    steps = parse_flow(flow(live_server.url + "/demo/", **kwargs))

    result, details = run_flow(steps, tmp_path)

    assert result == verdict, details
    assert (tmp_path / "screenshot.png").is_file()
