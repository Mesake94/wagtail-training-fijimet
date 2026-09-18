from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page


class HomePage(Page):
    """Site root: intro plus links to child sections."""

    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    # Home is the site root; these are the allowed child page types.
    subpage_types = [
        "weather_warnings.WarningIndexPage",
        "forecasts.ForecastIndexPage",
        "stations.StationDirectoryPage",
    ]
    parent_page_types = ["wagtailcore.Page"]

    class Meta:
        verbose_name = "Home page"
