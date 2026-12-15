from django.db import models

class Issue(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    steps = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="Open")
    created_at = models.DateTimeField(auto_now_add=True)
    
    
    last_test_result = models.CharField(max_length=30, default="Not tested")
    last_test_details = models.TextField(blank=True)
   
    previous_test_result = models.CharField(max_length=30, default="Not tested")
    fix_verified = models.BooleanField(default=False)

    similar_issue = models.ForeignKey(
    'self',
    on_delete=models.SET_NULL,
    null=True,
    blank=True
)

    similarity_score = models.FloatField(default=0)
    recorded_actions = models.JSONField(default=list, blank=True)
    flow = models.JSONField(default=list, blank=True)
    ever_reproduced = models.BooleanField(default=False)

    def __str__(self):
        return self.title