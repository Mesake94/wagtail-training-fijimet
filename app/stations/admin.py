from django.contrib import admin

from .models import Observation, Station


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "district", "is_active")
    list_filter = ("is_active", "district")
    search_fields = ("name", "code")


@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ("station", "observed_at", "temperature_c", "rainfall_mm")
    list_filter = ("station",)
    date_hierarchy = "observed_at"
