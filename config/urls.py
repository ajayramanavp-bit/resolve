from django.contrib import admin
from django.urls import path
from issues.views import (
    home, demo, run_test,
    record_demo, download_test,
    import_flow, run_imported_flow, evidence
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home),
    path('demo/', demo),
    path('test/<int:issue_id>/', run_test, name='run_test'),
    path('record/<int:issue_id>/', record_demo, name='record_demo'),
    path('download/<int:issue_id>/', download_test, name='download_test'),
    path('import/<int:issue_id>/', import_flow, name='import_flow'),
    path('replay/<int:issue_id>/', run_imported_flow, name='run_flow'),
    path('evidence/<int:issue_id>/<str:name>', evidence, name='evidence'),
]