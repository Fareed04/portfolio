from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import SimpleTestCase
from django.utils.timezone import localdate

from . import github_activity as github


class ActivityTests(SimpleTestCase):
    def setUp(self):
        self.today = localdate()
        self.counts = {
            (self.today - timedelta(days=i)).isoformat(): int(i in (1, 2, 5, 6, 7))
            for i in range(365)
        }
        directory = TemporaryDirectory(dir=github.settings.BASE_DIR)
        self.addCleanup(directory.cleanup)
        self.enterContext(patch.object(github, "SNAPSHOT", Path(directory.name) / "test.json"))

    def test_incomplete_day_and_gap(self):
        stats = github.summarize(self.counts, self.today)
        self.assertEqual((stats["total"], stats["current"], stats["best"]), (5, 2, 3))
        self.assertEqual(github.summarize(self.counts, self.today + timedelta(days=1))["current"], 0)
        self.counts[self.today.isoformat()] = 8
        self.assertEqual(github.summarize(self.counts, self.today)["current"], 3)

    def test_missing_snapshot_links_to_profile(self):
        response = self.client.get("/")
        self.assertContains(response, "View GitHub profile")
        self.assertNotContains(response, "current streak")

    def test_summary_refreshes_once_and_only_exposes_totals(self):
        github.cache.delete("github:refresh")
        self.addCleanup(github.cache.delete, "github:refresh")
        with patch.object(github, "fetch_counts", return_value=self.counts) as fetch, patch.object(
            github, "recent_projects", return_value=[]
        ):
            for _ in range(2):
                result = self.client.get("/github-activity/")
                self.assertEqual(result.status_code, 200)
                self.assertEqual(set(result.json()), {"total", "current", "best", "end"})
            fetch.assert_called_once()

    def test_partial_refresh_preserves_calendar(self):
        with patch.object(github, "fetch_counts", return_value=self.counts), patch.object(
            github, "recent_projects", side_effect=TimeoutError
        ):
            github.refresh(self.today)
            self.counts.pop(next(iter(self.counts)))
            with self.assertRaises(KeyError):
                github.refresh(self.today)
        self.assertContains(self.client.get("/"), "current streak")
        self.assertEqual(github.activity(self.today)["total"], 5)

    def test_public_calendar_markup(self):
        parser = github.CalendarParser()
        parser.feed('<td id="a" data-date="2026-12-01"></td>'
                    '<tool-tip for="a">1 contribution on December 1st.</tool-tip>')
        self.assertEqual(parser.counts, {"2026-12-01": 1})
