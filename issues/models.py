from django.db import models


class Issue(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    steps = models.TextField("Expected behaviour", blank=True)
    status = models.CharField(max_length=20, default="Open")
    created_at = models.DateTimeField(auto_now_add=True)

    flow = models.JSONField(default=list, blank=True)
    step_results = models.JSONField(default=list, blank=True)
    last_test_result = models.CharField(max_length=30, default="Not tested")
    last_test_details = models.TextField(blank=True)
    previous_test_result = models.CharField(max_length=30, default="Not tested")
    last_run_at = models.DateTimeField(null=True, blank=True)
    ever_reproduced = models.BooleanField(default=False)
    fix_verified = models.BooleanField(default=False)

    similar_issue = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True
    )
    similarity_score = models.FloatField(default=0)

    def __str__(self):
        return self.title

    @property
    def state(self):
        """(label, colour, what it means) shown to the user."""
        if not self.flow:
            return "Needs recording", "grey", "Import a browser recording of the bug."
        if self.fix_verified:
            return "Fix verified", "green", "This failed before and works now."
        if self.last_test_result == "Reproduced":
            return "Bug confirmed", "red", "A real browser followed the steps and the bug happened."
        if self.last_test_result == "Not reproduced":
            return "Not reproduced", "green", "The app behaved as expected."
        if self.last_test_result == "Could not run":
            return "Could not run", "amber", "A step failed, so nothing is proven yet."
        return "Ready to run", "blue", "Run the flow to check whether the bug happens."
