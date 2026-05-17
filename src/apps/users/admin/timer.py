from ..models import VisitTimer
from django.contrib import admin


@admin.register(VisitTimer)
class VisitTimerAdmin(admin.ModelAdmin):
    list_display = ['id', 'ip_address', 'start_time', 'duration_hours']
