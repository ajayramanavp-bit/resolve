from django.contrib import admin
from django.urls import path
from issues.views import (
    home, demo, run_test,
    record_demo, download_test
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home),
    path('demo/', demo),
    path('test/<int:issue_id>/', run_test, name='run_test'),
    path('record/<int:issue_id>/', record_demo, name='record_demo'),
    path('download/<int:issue_id>/', download_test, name='download_test'),
]