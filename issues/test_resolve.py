import json

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from . import views
from .export import generate_test
from .models import Issue
from .recorder import FlowError, parse_flow
from .replay import COULD_NOT_RUN, NOT_REPRODUCED, REPRODUCED, run_flow


def recording(url, expected="₹900", button="#apply"):
    return json.dumps({"steps": [
        {"type": "setViewport", "width": 800, "height": 600},
        {"type": "navigate", "url": url},
        {"type": "change", "value": "SAVE10", "selectors": [["#coupon"]]},
        {"type": "click", "selectors": [["aria/Apply"], [button]]},
        {"type": "waitForElement", "selectors": [["#total"]],
         "properties": {"innerText": expected}},
    ]})


LOCAL = "http://127.0.0.1:8000/shop/"


@pytest.mark.django_db
def test_create_issue_and_flag_duplicate(client):
    data = {"title": "Coupon broken", "description": "Total does not change"}
    client.post("/", data)
    client.post("/", data)
    assert Issue.objects.order_by("id").last().similar_issue is not None


@pytest.mark.django_db
def test_import_and_pages_render(client):
    issue = Issue.objects.create(title="Coupon", description="Broken")
    upload = SimpleUploadedFile("flow.json", recording(LOCAL).encode())
    client.post(f"/import/{issue.id}/", {"flow": upload})
    issue.refresh_from_db()
    assert len(issue.flow) == 4
    assert b"Ready to run" in client.get(f"/issue/{issue.id}/").content
    assert client.get("/").status_code == 200


@pytest.mark.django_db
def test_cannot_run_without_a_recording(client):
    issue = Issue.objects.create(title="No steps", description="None")
    assert client.post(f"/replay/{issue.id}/").status_code == 400


@pytest.mark.django_db
def test_fix_is_verified_only_after_a_real_failure(client, monkeypatch):
    issue = Issue.objects.create(title="Coupon", description="Broken", flow=parse_flow(recording(LOCAL)))
    for verdict, expected in [(NOT_REPRODUCED, False), (REPRODUCED, False),
                              (COULD_NOT_RUN, False), (NOT_REPRODUCED, True)]:
        monkeypatch.setattr(views, "run_flow", lambda *a, v=verdict: (v, "", []))
        client.post(f"/replay/{issue.id}/")
        issue.refresh_from_db()
        assert issue.fix_verified is expected


def test_rejects_address_outside_allow_list():
    with pytest.raises(FlowError, match="not allowed"):
        parse_flow(recording("http://example.com/"))


def test_requires_final_assertion():
    data = json.loads(recording(LOCAL))
    data["steps"].pop()
    with pytest.raises(FlowError, match="assertion"):
        parse_flow(json.dumps(data))


def test_password_is_not_stored():
    data = json.loads(recording(LOCAL))
    data["steps"].insert(2, {"type": "change", "value": "hunter2", "selectors": [["#password"]]})
    assert "hunter2" not in json.dumps(parse_flow(json.dumps(data)))


def test_exported_test_is_valid_python():
    code = generate_test(parse_flow(recording(LOCAL)))
    compile(code, "test_bug.py", "exec")
    assert "to_have_text('₹900')" in code


@pytest.mark.parametrize("kwargs, verdict", [
    ({"expected": "₹1000"}, NOT_REPRODUCED),
    ({}, REPRODUCED),
    ({"button": "#missing"}, COULD_NOT_RUN),
])
def test_verdicts_in_a_real_browser(live_server, settings, tmp_path, kwargs, verdict):
    settings.RESOLVE_ALLOWED_ORIGINS = [live_server.url]
    steps = parse_flow(recording(live_server.url + "/shop/", **kwargs))

    result, details, report = run_flow(steps, tmp_path)

    assert result == verdict, details
    assert len(report) == len(steps)
    assert (tmp_path / "screenshot.png").is_file()
