from django.contrib import admin

from ..models import UserTelegramData


@admin.register(UserTelegramData)
class UserTelegramDataAdmin(admin.ModelAdmin):
    list_display = (
        "tg_id",
        "name",
        "phone_number",
        "language",
        "created_at",
        "updated_at",
    )
    list_filter = ("language", "created_at")
    search_fields = ("tg_id", "name", "phone_number")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
