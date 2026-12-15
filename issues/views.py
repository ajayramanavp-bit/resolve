from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .export import generate_test
from .forms import Issueform
from .models import Issue
from .recorder import MAX_FILE_BYTES, FlowError, parse_flow
from .replay import NOT_REPRODUCED, REPRODUCED, run_flow
from .similarity import find_similar_issue


def home(request):
    form = Issueform(request.POST or None)
    if request.method == "POST" and form.is_valid():
        issue = form.save(commit=False)
        issue.similar_issue, issue.similarity_score = find_similar_issue(
            issue.title, issue.description
        )
        issue.save()
        return redirect("detail", issue.id)

    issues = list(Issue.objects.order_by("-created_at"))
    labels = [issue.state[0] for issue in issues]
    return render(request, "issues/home.html", {
        "form": form,
        "issues": issues,
        "total": len(issues),
        "confirmed": labels.count("Bug confirmed"),
        "verified": labels.count("Fix verified"),
    })


def detail(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    folder = settings.EVIDENCE_ROOT / str(issue.id)
    return render(request, "issues/detail.html", {
        "issue": issue,
        "has_evidence": bool(issue.last_run_at) and (folder / "screenshot.png").is_file(),
    })


def shop(request):
    """A tiny sample app with a deliberate bug, used to demonstrate Resolve."""
    return render(request, "issues/shop.html")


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

    issue.step_results = []
    issue.last_test_result = issue.previous_test_result = "Not tested"
    issue.last_test_details = ""
    issue.last_run_at = None
    issue.ever_reproduced = issue.fix_verified = False
    issue.save()
    return redirect("detail", issue.id)


@require_POST
def run_imported_flow(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    if not issue.flow:
        return HttpResponseBadRequest("Import a flow first")

    verdict, details, report = run_flow(issue.flow, settings.EVIDENCE_ROOT / str(issue.id))

    issue.previous_test_result = issue.last_test_result
    issue.last_test_result = verdict
    issue.last_test_details = details
    issue.step_results = report
    issue.last_run_at = timezone.now()
    # "Could not run" says nothing about the bug, so it never verifies a fix.
    if verdict == REPRODUCED:
        issue.ever_reproduced = True
    issue.fix_verified = verdict == NOT_REPRODUCED and issue.ever_reproduced
    issue.save()
    return redirect("detail", issue.id)


def download_test(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id)
    if not issue.flow:
        return HttpResponseBadRequest("Import a flow first")
    response = HttpResponse(generate_test(issue.flow), content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="test_issue_{issue.id}.py"'
    return response


def evidence(request, issue_id, name):
    issue = get_object_or_404(Issue, id=issue_id)
    path = settings.EVIDENCE_ROOT / str(issue.id) / name
    if name not in ("screenshot.png", "trace.zip") or not path.is_file():
        raise Http404("No evidence yet")
    return FileResponse(path.open("rb"), filename=name)
