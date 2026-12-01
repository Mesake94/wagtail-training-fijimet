from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField, StreamField
from wagtail import blocks
from wagtail.models import Page


class ForecastIndexPage(Page):
    """Lists child ForecastPage entries under /forecasts/."""
    intro = RichTextField(blank=True)
    subtitle = models.CharField(max_length=128, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("subtitle"),
    ]

    subpage_types = ["forecasts.ForecastPage"]
    parent_page_types = ["home.HomePage"]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["forecasts"] = (
            ForecastPage.objects.child_of(self).live().order_by("-first_published_at")
        )
        return context

    class Meta:
        verbose_name = "Forecasts index"


class ForecastPage(Page):
    """A district / area forecast with flexible StreamField modules."""

    area_name = models.CharField(
        max_length=128,
        blank=True,
        help_text="District or area name shown above the forecast body.",
    )
    body = StreamField(
        [
            ("heading", blocks.CharBlock(form_classname="title")),
            ("paragraph", blocks.RichTextBlock()),
            ("alert", blocks.TextBlock(help_text="Highlight / caution text")),
        ],
        use_json_field=True,
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("area_name"),
        FieldPanel("body"),
    ]

    subpage_types = []
    parent_page_types = ["forecasts.ForecastIndexPage"]

    class Meta:
        verbose_name = "Forecast page"
