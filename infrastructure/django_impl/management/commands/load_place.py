
import json
from urllib.request import urlopen, Request
from django.core.management.base import BaseCommand, CommandError

from infrastructure.django_impl.repositories import DjangoPlaceRepository
from application.use_cases import import_place_from_json_uc


class Command(BaseCommand):
    help = "Load a single place from a JSON URL and store it into the database (with images)."

    def add_arguments(self, parser):
        parser.add_argument("url", type=str, help="URL to JSON payload describing a Place")

    def handle(self, *args, **options):
        url = options["url"]
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; WhereToGo/1.0)"})
            with urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            raise CommandError(f"Failed to fetch JSON from {url}: {exc}")

        repo = DjangoPlaceRepository()
        place_id = import_place_from_json_uc(repo, payload)
        self.stdout.write(self.style.SUCCESS(f"Loaded place id={place_id} from {url}"))
