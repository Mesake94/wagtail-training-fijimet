from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page


class Station(models.Model):
    """Operational weather station — Django model, not a Wagtail page."""

    name = models.CharField(max_length=128)
    code = models.CharField(max_length=32, unique=True)
    district = models.CharField(max_length=128, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Station"
        verbose_name_plural = "Stations"

    def __str__(self):
        return f"{self.name} ({self.code})"


class Observation(models.Model):
    """A single observation reading for a station."""

    station = models.ForeignKey(
        Station, on_delete=models.CASCADE, related_name="observations"
    )
    observed_at = models.DateTimeField()
    temperature_c = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True
    )
    rainfall_mm = models.DecimalField(
        max_digits=7, decimal_places=1, null=True, blank=True
    )
    wind_speed_kt = models.DecimalField(
        max_digits=5, decimal_places=1, null=True, blank=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-observed_at"]
        verbose_name = "Observation"
        verbose_name_plural = "Observations"

    def __str__(self):
        return f"{self.station.code} @ {self.observed_at:%Y-%m-%d %H:%M}"


class StationDirectoryPage(Page):
    """Public page that lists Station records from the database."""

    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    subpage_types = []
    parent_page_types = ["home.HomePage"]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["stations"] = Station.objects.filter(is_active=True)
        return context

    class Meta:
        verbose_name = "Station directory"
