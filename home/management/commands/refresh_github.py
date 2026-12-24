from django.core.management.base import BaseCommand, CommandError
from django.utils.timezone import localdate

from home.github_activity import refresh


class Command(BaseCommand):
    help = "Refresh the portfolio's GitHub calendar"

    def handle(self, **options):
        try:
            refresh(localdate())
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise CommandError("GitHub refresh failed. Previous calendar retained.") from exc
        self.stdout.write("GitHub calendar updated.")
