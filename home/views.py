from django.http import Http404, JsonResponse
from django.views.decorators.http import require_GET
from django.shortcuts import render
from django.utils.timezone import localdate

from .booking_demo import AvailabilityForm, available_cars
from .content import CERTIFICATIONS, EARLIER_PROJECTS
from .engineering import ENGINEERING
from .github_activity import LOGIN, activity, refresh_if_due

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


@require_GET
def github_summary(request):
    today = localdate()
    try:
        refresh_if_due(today)
    except (OSError, ValueError, KeyError, TypeError):
        return JsonResponse({"error": "Refresh failed"}, status=503)
    stats = activity(today)
    if not stats or stats["stale"]:
        return JsonResponse({"error": "Calendar unavailable"}, status=503)
    return JsonResponse({key: stats[key] for key in ("end", "total", "current", "best")})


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
