
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Issue
from .forms import Issueform
from .automation import reproduce_bug
from .similarity import find_similar_issue
import json
from django.http import HttpResponseBadRequest
from django.http import HttpResponse
from .test_generator import generate_test
from django.conf import settings
from django.http import FileResponse, Http404
from .recorder import parse_flow, FlowError, MAX_FILE_BYTES
from .replay import run_flow, REPRODUCED, NOT_REPRODUCED


def home(request):
    if request.method == 'POST':
        form = Issueform(request.POST)

        if form.is_valid():
            issue = form.save(commit=False)

            similar, score = find_similar_issue(
                issue.title, issue.description
            )

            issue.similar_issue = similar
            issue.similarity_score = score

            issue.save()

            return redirect('/')

    else:
        form = Issueform()

    issues = Issue.objects.all().order_by('-created_at')
    return render(request, 'issues/home.html', {
    'form': form,
    'issues': issues,
    'total_issues': issues.count(),
    'failed_tests': issues.filter(
        last_test_result__in=["Failed", "Reproduced"]
    ).count(),
    'passed_tests': issues.filter(
        last_test_result__in=["Passed", "Not reproduced"]
    ).count(),
    'verified_fixes': issues.filter(
        fix_verified=True
    ).count()
})

def demo(request):
    return render(request, 'issues/demo.html')


@require_POST
def run_test(request, issue_id):

    issue = get_object_or_404(Issue, id=issue_id)

    if not issue.recorded_actions:
        return HttpResponseBadRequest("Record actions first")

    result, details = reproduce_bug(issue.recorded_actions)

    issue.previous_test_result = issue.last_test_result
    issue.last_test_result = result
    issue.last_test_details = details

    if result == "Passed":
        if issue.previous_test_result == "Failed":
            issue.fix_verified = True
    else:
        issue.fix_verified = False

    issue.save()

    return redirect('/')
def record_demo(request, issue_id):

    issue = get_object_or_404(Issue, id=issue_id)

    if request.method == 'POST':

        try:
            actions = json.loads(request.POST.get('actions', '[]'))
        except ValueError:
            return HttpResponseBadRequest("Invalid recording")

        if not isinstance(actions, list) or not 1 <= len(actions) <= 20:
            return HttpResponseBadRequest("Invalid recording")

        for action in actions:
            if action not in ['login', 'search']:
                return HttpResponseBadRequest("Unsupported action")

        issue.recorded_actions = actions
        issue.last_test_result = "Not tested"
        issue.previous_test_result = "Not tested"
        issue.last_test_details = ""
        issue.fix_verified = False

        issue.save()

        return redirect('/')

    return render(request, 'issues/demo.html', {
        'issue': issue
    })
def download_test(request, issue_id):

    issue = get_object_or_404(Issue, id=issue_id)

    if not issue.recorded_actions:
        return HttpResponseBadRequest("Record actions first")

    code = generate_test(issue.recorded_actions)

    response = HttpResponse(
        code,
        content_type="text/plain"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="test_issue_{issue.id}.py"'
    )

    return response


@require_POST
def import_flow(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    upload = request.FILES.get("flow")

    if not upload or upload.size > MAX_FILE_BYTES:
        return HttpResponseBadRequest("Choose a Recorder JSON file under 200 KB")

    try:
        issue.flow = parse_flow(upload.read())
    except FlowError as error:
        return HttpResponseBadRequest(str(error), content_type="text/plain")

    issue.last_test_result = "Not tested"
    issue.previous_test_result = "Not tested"
    issue.last_test_details = ""
    issue.fix_verified = False
    issue.ever_reproduced = False
    issue.save()
    return redirect('/')


@require_POST
def run_imported_flow(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)

    if not issue.flow:
        return HttpResponseBadRequest("Import a flow first")

    verdict, details = run_flow(issue.flow, settings.EVIDENCE_ROOT / str(issue.id))

    issue.previous_test_result = issue.last_test_result
    issue.last_test_result = verdict
    issue.last_test_details = details

    # "Could not run" says nothing about the bug, so it never verifies a fix.
    if verdict == REPRODUCED:
        issue.ever_reproduced = True
    issue.fix_verified = verdict == NOT_REPRODUCED and issue.ever_reproduced
    issue.save()
    return redirect('/')


def evidence(request, issue_id, name):
    issue = get_object_or_404(Issue, id=issue_id)
    path = settings.EVIDENCE_ROOT / str(issue.id) / name

    if name not in ("screenshot.png", "trace.zip") or not path.is_file():
        raise Http404("No evidence yet")

    return FileResponse(path.open("rb"), filename=name)
