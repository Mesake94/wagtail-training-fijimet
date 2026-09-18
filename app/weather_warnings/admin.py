from django.contrib import admin

from .models import Disclaimer, WarningCategory

admin.site.register(WarningCategory)
admin.site.register(Disclaimer)
