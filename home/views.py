from django.http import Http404
from django.shortcuts import render
from django.utils.timezone import localdate

from .booking_demo import AvailabilityForm, available_cars
from .content import CERTIFICATIONS, EARLIER_PROJECTS
from .engineering import ENGINEERING
from .github_activity import LOGIN, activity

PROJECTS = ENGINEERING + EARLIER_PROJECTS
PROFILE = {
    "name": "Fareed Ologundudu",
    "email": "ologundudufareed@gmail.com",
    "linkedin": "https://linkedin.com/in/fareed-ologundudu-129506249",
    "github": f"https://github.com/{LOGIN}",
}


def home(request):
    context = {
        "profile": PROFILE,
        "projects": PROJECTS,
        "categories": list(dict.fromkeys(p["filter_category"] for p in PROJECTS)),
        "certifications": CERTIFICATIONS,
        "activity": activity(localdate()),
    }
    return render(request, "home/home.html", context)


def project_detail(request, project_id):
    project = next((item for item in PROJECTS if item["id"] == project_id), None)

    if not project:
        raise Http404("Project not found")

    context = {"project": project, "profile": PROFILE}
    if project["diagram"] == "fleet":
        form = AvailabilityForm(request.GET or None)
        context["form"] = form
        if form.is_valid():
            context.update(checked=True, available=available_cars(**form.cleaned_data))
    return render(request, "home/project_detail.html", context)
