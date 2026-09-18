# Fiji MET — Wagtail training

A starter Wagtail CMS project for Fiji Meteorological Service IT staff.

## Page tree

```text
HomePage
  WarningIndexPage
    WarningPage
  ForecastIndexPage
    ForecastPage
  StationDirectoryPage   (lists Django Station records)
```

Django models (not pages): `Station`, `Observation`.

Snippets: `WarningCategory`, `Disclaimer`.

## Quick start

```bash
docker compose up --build
```

On first boot the container migrates the database and runs `setup_fiji_met` to create the starter page tree and sample data.

In another shell, create an admin user:

```bash
docker compose run --rm app python manage.py createsuperuser
```

Then open:

| URL | Purpose |
| --- | --- |
| http://localhost:8000/ | Public site |
| http://localhost:8000/admin/ | Wagtail admin (pages, media, snippets) |
| http://localhost:8000/django-admin/ | Django admin (Station, Observation) |

Rebuild sample content (destructive to existing pages under root):

```bash
docker compose run --rm app python manage.py setup_fiji_met --force
```

## Apps

| App | Role |
| --- | --- |
| `home` | `HomePage` site root |
| `weather_warnings` | Warning index/pages + category/disclaimer snippets |
| `forecasts` | Forecast index/pages with StreamField body |
| `stations` | `StationDirectoryPage` + `Station` / `Observation` models |
| `search` | Simple site search view |

Named `weather_warnings` (not `warnings`) to avoid clashing with Python’s stdlib `warnings` module.

## Mental model (from training guide)

```text
Page model (Python)
  -> fields + panels (authoring UI)
  -> page tree (URL path)
  -> template (HTML)
  -> published page (browser)
```

Use Wagtail pages for publishable content. Use Django models for operational data such as stations and observations.
