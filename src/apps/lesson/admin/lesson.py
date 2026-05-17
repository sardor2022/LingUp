from django.contrib import admin

from ..models import Lesson


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "created_at", "updated_at")
    list_filter = ("category", "created_at")
    search_fields = ("name", "category__name")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
