"""
URL configuration for the Fiji MET Wagtail training project.

- /admin/         -> Wagtail admin (authors)
- /django-admin/  -> Django admin (developers / raw models)
- /               -> Wagtail page tree (catch-all)
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

from search import views as search_views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("search/", search_views.search, name="search"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Wagtail page serving must come last (catch-all).
urlpatterns += [
    path("", include(wagtail_urls)),
]
