from django.contrib import admin

from ..models import UserImage


@admin.register(UserImage)
class UserImageAdmin(admin.ModelAdmin):
    list_display = ("id", "image", "created_at", "updated_at")
    ordering = ("-created_at",)
    readonly_fields = ("image", "created_at", "updated_at")
