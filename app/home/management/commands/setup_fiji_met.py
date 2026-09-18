"""
Create the starter Fiji MET page tree and sample operational data.

Usage (inside the app container):
  python manage.py setup_fiji_met
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from wagtail.models import Page, Site

from forecasts.models import ForecastIndexPage, ForecastPage
from home.models import HomePage
from stations.models import Observation, Station, StationDirectoryPage
from weather_warnings.models import (
    Disclaimer,
    WarningCategory,
    WarningIndexPage,
    WarningPage,
)


class Command(BaseCommand):
    help = "Create Home / Warnings / Forecasts / Stations page tree and sample data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Delete existing non-root content pages before recreating",
        )

    def handle(self, *args, **options):
        root = Page.get_first_root_node()
        if root is None:
            self.stderr.write("No Wagtail root page found. Run migrate first.")
            return

        existing_home = HomePage.objects.first()
        if existing_home and not options["force"]:
            self.stdout.write(
                self.style.WARNING(
                    "HomePage already exists. Use --force to rebuild sample tree."
                )
            )
            self._ensure_site(existing_home)
            return

        # Remove Wagtail's default welcome page (and any prior sample tree).
        for child in list(root.get_children()):
            child.delete()
        # treebeard can leave numchild stale after deletes; fix before add_child.
        Page.objects.filter(pk=root.pk).update(numchild=0)
        root = Page.objects.get(pk=root.pk)
        self.stdout.write("Cleared pages under root.")

        home = HomePage(
            title="Home",
            slug="home",
            intro="<p>Welcome to the Fiji MET public information site (training).</p>",
        )
        root.add_child(instance=home)
        home.save_revision().publish()

        warnings_index = WarningIndexPage(
            title="Warnings",
            slug="warnings",
            intro="<p>Current weather warnings and alerts.</p>",
        )
        home.add_child(instance=warnings_index)
        warnings_index.save_revision().publish()

        forecasts_index = ForecastIndexPage(
            title="Forecasts",
            slug="forecasts",
            intro="<p>District and area forecasts.</p>",
        )
        home.add_child(instance=forecasts_index)
        forecasts_index.save_revision().publish()

        stations_page = StationDirectoryPage(
            title="Stations",
            slug="stations",
            intro="<p>Active weather observation stations.</p>",
        )
        home.add_child(instance=stations_page)
        stations_page.save_revision().publish()

        severe, _ = WarningCategory.objects.get_or_create(
            slug="severe",
            defaults={"name": "Severe", "description": "Severe weather warning"},
        )
        WarningCategory.objects.get_or_create(
            slug="moderate",
            defaults={"name": "Moderate", "description": "Moderate warning"},
        )
        WarningCategory.objects.get_or_create(
            slug="advisory",
            defaults={"name": "Advisory", "description": "Advisory notice"},
        )

        disclaimer, _ = Disclaimer.objects.get_or_create(
            title="Standard disclaimer",
            defaults={
                "body": (
                    "<p>This is a training site. Official warnings are issued "
                    "by Fiji Meteorological Service through authorised channels.</p>"
                )
            },
        )

        rain = WarningPage(
            title="Heavy Rain Warning",
            slug="heavy-rain",
            summary="<p>Heavy rain expected over parts of Viti Levu.</p>",
            category=severe,
            disclaimer=disclaimer,
            issued_at=timezone.now(),
            body=[
                ("heading", "Areas affected"),
                ("paragraph", "<p>Central and eastern districts.</p>"),
                ("alert", "Flash flooding possible in low-lying areas."),
            ],
        )
        warnings_index.add_child(instance=rain)
        rain.save_revision().publish()

        cyclone = WarningPage(
            title="Tropical Cyclone Alert",
            slug="tropical-cyclone-alert",
            summary="<p>A tropical disturbance is under watch.</p>",
            category=severe,
            disclaimer=disclaimer,
            issued_at=timezone.now(),
            body=[
                ("heading", "Status"),
                ("paragraph", "<p>Monitor updates from Fiji MET.</p>"),
            ],
        )
        warnings_index.add_child(instance=cyclone)
        cyclone.save_revision().publish()

        suva = ForecastPage(
            title="Suva District Forecast",
            slug="suva-district-forecast",
            area_name="Suva",
            body=[
                ("heading", "Today"),
                ("paragraph", "<p>Partly cloudy with brief showers.</p>"),
                ("alert", "Coastal winds 15–20 knots."),
            ],
        )
        forecasts_index.add_child(instance=suva)
        suva.save_revision().publish()

        station, _ = Station.objects.get_or_create(
            code="SUVA",
            defaults={
                "name": "Suva",
                "district": "Central",
                "latitude": "-18.141600",
                "longitude": "178.441900",
                "is_active": True,
            },
        )
        Station.objects.get_or_create(
            code="NADI",
            defaults={
                "name": "Nadi",
                "district": "Western",
                "latitude": "-17.755400",
                "longitude": "177.443000",
                "is_active": True,
            },
        )
        Observation.objects.get_or_create(
            station=station,
            observed_at=timezone.now().replace(minute=0, second=0, microsecond=0),
            defaults={
                "temperature_c": "28.5",
                "rainfall_mm": "2.0",
                "wind_speed_kt": "12.0",
            },
        )

        self._ensure_site(home)
        self._ensure_superuser_hint()

        self.stdout.write(self.style.SUCCESS("Fiji MET starter structure ready."))
        self.stdout.write("  /                  Home")
        self.stdout.write("  /warnings/         Warnings index")
        self.stdout.write("  /warnings/heavy-rain/")
        self.stdout.write("  /forecasts/        Forecasts index")
        self.stdout.write("  /stations/         Station directory")
        self.stdout.write("  /admin/            Wagtail admin")
        self.stdout.write("  /django-admin/     Django admin (Station, Observation)")

    def _ensure_site(self, home: HomePage) -> None:
        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            Site.objects.create(
                hostname="localhost",
                port=8000,
                root_page=home,
                is_default_site=True,
                site_name="Fiji MET",
            )
        else:
            site.root_page = home
            site.hostname = "localhost"
            site.port = 8000
            site.site_name = "Fiji MET"
            site.save()

    def _ensure_superuser_hint(self) -> None:
        User = get_user_model()
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write(
                "Create a superuser with:\n"
                "  docker compose run --rm app python manage.py createsuperuser"
            )
