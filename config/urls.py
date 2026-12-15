from django.contrib import admin
from django.urls import path

from issues import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("shop/", views.shop, name="shop"),
    path("issue/<int:issue_id>/", views.detail, name="detail"),
    path("import/<int:issue_id>/", views.import_flow, name="import_flow"),
    path("replay/<int:issue_id>/", views.run_imported_flow, name="run_flow"),
    path("test/<int:issue_id>/", views.download_test, name="download_test"),
    path("evidence/<int:issue_id>/<str:name>", views.evidence, name="evidence"),
]
