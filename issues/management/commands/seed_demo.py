from django.core.management.base import BaseCommand

from issues.models import Issue

URL = "http://127.0.0.1:8000/shop/"


class Command(BaseCommand):
    help = "Add the sample shop bug so the app can be demonstrated."

    def handle(self, *args, **options):
        Issue.objects.update_or_create(
            title="Coupon SAVE10 does not reduce the total",
            defaults={
                "description": "Applying the coupon at checkout leaves the price unchanged.",
                "steps": "The total should drop from ₹1000 to ₹900.",
                "flow": [
                    {"type": "navigate", "url": URL},
                    {"type": "change", "selector": "#coupon", "secret": False, "value": "SAVE10"},
                    {"type": "click", "selector": "#apply"},
                    {"type": "waitForElement", "selector": "#total", "text": "₹900"},
                ],
            },
        )
        self.stdout.write("Sample issue ready.")
