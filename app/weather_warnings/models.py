from django.db import models

from modelcluster.fields import ParentalKey
from wagtail.admin.panels import FieldPanel, InlinePanel
from wagtail.fields import RichTextField, StreamField
from wagtail import blocks
from wagtail.models import Orderable, Page
from wagtail.snippets.models import register_snippet


@register_snippet
class WarningCategory(models.Model):
    """Reusable severity / category choice (snippet, not a page)."""

    name = models.CharField(max_length=64)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("description"),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Warning category"
        verbose_name_plural = "Warning categories"
        ordering = ["name"]


@register_snippet
class Disclaimer(models.Model):
    """Shared disclaimer text used across warning pages."""

    title = models.CharField(max_length=128)
    body = RichTextField()

    panels = [
        FieldPanel("title"),
        FieldPanel("body"),
    ]

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Disclaimer"
        verbose_name_plural = "Disclaimers"


class WarningIndexPage(Page):
    """Lists child WarningPage entries under /warnings/."""

    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    subpage_types = ["weather_warnings.WarningPage"]
    parent_page_types = ["home.HomePage"]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["warnings"] = (
            WarningPage.objects.child_of(self).live().order_by("-first_published_at")
        )
        return context

    class Meta:
        verbose_name = "Warnings index"


class WarningPage(Page):
    """A single weather warning / alert."""

    summary = RichTextField(blank=True)
    category = models.ForeignKey(
        WarningCategory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    disclaimer = models.ForeignKey(
        Disclaimer,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(
        [
            ("heading", blocks.CharBlock(form_classname="title")),
            ("paragraph", blocks.RichTextBlock()),
            ("alert", blocks.TextBlock(help_text="Short alert / bulletin text")),
        ],
        use_json_field=True,
        blank=True,
    )
    issued_at = models.DateTimeField(null=True, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("summary"),
        FieldPanel("category"),
        FieldPanel("issued_at"),
        FieldPanel("body"),
        FieldPanel("disclaimer"),
        InlinePanel("contact_offices", label="Contact offices"),
    ]

    subpage_types = []
    parent_page_types = ["weather_warnings.WarningIndexPage"]

    class Meta:
        verbose_name = "Warning page"


class WarningContactOffice(Orderable):
    """Contact office details attached to a warning page."""

    page = ParentalKey(
        WarningPage, on_delete=models.CASCADE, related_name="contact_offices"
    )
    office_name = models.CharField(max_length=128)
    phone = models.CharField(max_length=64, blank=True)
    email = models.EmailField(blank=True)

    panels = [
        FieldPanel("office_name"),
        FieldPanel("phone"),
        FieldPanel("email"),
    ]
