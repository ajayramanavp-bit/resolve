
import pytest
from unittest.mock import patch
from .models import Issue
from .similarity import find_similar_issue
from .test_generator import generate_test


@pytest.mark.django_db
def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_issue_creation(client):
    client.post("/", {
        "title": "Login error",
        "description": "Login button not working",
        "steps": "Click login"
    })

    assert Issue.objects.count() == 1


@pytest.mark.django_db
def test_duplicate_detection():
    Issue.objects.create(
        title="Login error",
        description="Login button not working"
    )

    similar, score = find_similar_issue(
        "Login error",
        "Login button not working"
    )

    assert similar is not None
    assert score >= 40


@pytest.mark.django_db
def test_action_recording(client):
    issue = Issue.objects.create(
        title="Search error",
        description="Search failed"
    )

    client.post(f"/record/{issue.id}/", {
        "actions": '["login", "search"]'
    })

    issue.refresh_from_db()

    assert issue.recorded_actions == ["login", "search"]


@pytest.mark.django_db
def test_fix_verification(client):
    issue = Issue.objects.create(
        title="Search error",
        description="Search failed",
        recorded_actions=["search"],
        last_test_result="Failed"
    )

    with patch("issues.views.reproduce_bug",
               return_value=("Passed", "Search completed")):
        client.post(f"/test/{issue.id}/")

    issue.refresh_from_db()

    assert issue.fix_verified is True


def test_script_generation():
    code = generate_test(["login", "search"])

    assert "#login" in code
    assert "#search" in code

    compile(code, "generated_test.py", "exec")


@pytest.mark.django_db
def test_run_without_recording_is_rejected(client):
    issue = Issue.objects.create(title="No steps", description="Nothing recorded")

    response = client.post(f"/test/{issue.id}/")
    issue.refresh_from_db()

    assert response.status_code == 400
    assert issue.last_test_result == "Not tested"

