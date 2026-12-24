from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("github-activity/", views.github_summary, name="github-summary"),
    path("project/<int:project_id>/", views.project_detail, name="project_detail"),
]
