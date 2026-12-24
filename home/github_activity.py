"""Collect public profile activity outside the request cycle."""
import json
import os
import re
import time
from datetime import date, timedelta
from html.parser import HTMLParser
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.cache import cache

from .engineering import ENGINEERING

SNAPSHOT = settings.BASE_DIR / ".github-activity.json"
LOGIN = "Fareed04"


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.cells[attrs["id"]] = attrs["data-date"]
        if tag == "tool-tip":
            self.target = attrs.get("for")

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None

    def handle_data(self, data):
        if self.target in self.cells:
            match = re.match(r"(No|[0-9,]+) contributions? on ", data.strip())
            if match:
                value = match[1].replace(",", "")
                self.counts[self.cells[self.target]] = 0 if value == "No" else int(value)


def fetch_counts():
    token = os.getenv("GITHUB_TOKEN")
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar { weeks { contributionDays { date contributionCount } } }
            }
          }
        }"""
        body = json.dumps({"query": query, "variables": {"login": LOGIN}}).encode()
        request = Request("https://api.github.com/graphql", data=body, headers={
            "Authorization": f"Bearer {token}", "Content-Type": "application/json",
        })
        with urlopen(request, timeout=10) as response:
            result = json.load(response)
        if result.get("errors"):
            raise ValueError("GitHub rejected the calendar query")
        calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        return {d["date"]: d["contributionCount"]
                for week in calendar["weeks"] for d in week["contributionDays"]}

    parser = CalendarParser()
    request = Request(f"https://github.com/users/{LOGIN}/contributions",
                      headers={"Accept-Language": "en"})
    with urlopen(request, timeout=10) as response:
        parser.feed(response.read().decode())
    return parser.counts


def summarize(counts, today):
    end = min(today, date.fromisoformat(max(counts)))
    start = end - timedelta(days=364)
    cells = [None] * ((start.weekday() + 1) % 7)
    total = run = best = current = 0
    for offset in range(365):
        day = start + timedelta(days=offset)
        count = counts[day.isoformat()]
        if type(count) is not int or count < 0:
            raise ValueError("Invalid contribution count")
        total += count
        run = run + 1 if count else 0
        best = max(best, run)
        # An unfinished day should not break yesterday's streak.
        if day != today or count:
            current = run
        cells.append({"date": day, "count": count, "level": min(count.bit_length(), 4)})
    weeks = []
    for i in range(0, len(cells), 7):
        week = cells[i:i + 7]
        month = next((d["date"] for d in week if d and d["date"].day == 1), None)
        weeks.append({"days": week, "month": month if i + 21 <= len(cells) else None})
    return dict(weeks=weeks, total=total, current=current, best=best, end=end,
                stale=end < today - timedelta(days=1))


def recent_projects():
    allowed = {project.get("github") for project in ENGINEERING}
    allowed.add(f"https://github.com/{LOGIN}/portfolio")
    with urlopen(f"https://api.github.com/users/{LOGIN}/events/public", timeout=8) as response:
        events = json.load(response)
    projects = {}
    for event in events:
        name = event["repo"]["name"]
        url = f"https://github.com/{name}"
        if event["type"] == "PushEvent" and url in allowed:
            projects.setdefault(url, name.split("/")[-1])
    return list(projects.items())[:3]


def refresh(today):
    counts = fetch_counts()
    if summarize(counts, today)["stale"]:
        raise ValueError("Calendar is out of date")
    try:
        recent = recent_projects()
    except (OSError, ValueError, KeyError, TypeError):
        recent = []
    with NamedTemporaryFile("w", dir=SNAPSHOT.parent, prefix=".github-activity",
                            delete=False) as output:
        json.dump({"counts": counts, "recent": recent}, output)
    os.replace(output.name, SNAPSHOT)


def refresh_if_due(today):
    """Limit upstream requests even if the public summary is polled often."""
    try:
        if time.time() - SNAPSHOT.stat().st_mtime < 3 * 3600:
            return
    except FileNotFoundError:
        pass
    if cache.add("github:refresh", True, timeout=900):
        refresh(today)


def activity(today):
    try:
        key = f"github:{today}:{SNAPSHOT.stat().st_mtime_ns}"
        result = cache.get(key)
        if result is None:
            data = json.loads(SNAPSHOT.read_text())
            result = summarize(data["counts"], today)
            result["recent"] = data["recent"]
            cache.set(key, result, 3600)
        return result
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
