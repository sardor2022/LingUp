from django.contrib import admin

from ..models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("id", 'price_list', "name", "status", "created_at", "updated_at")
    list_filter = ("price_list", "status", "created_at")
    search_fields = ("name",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
