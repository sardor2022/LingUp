from django.contrib import admin

from ..models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "tg_id",
        "phone_number",
        "short_description",
        "created_at",
        "updated_at",
    )
    search_fields = ("full_name", "phone_number", "description")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")

    def short_description(self, obj):
        return (
            (obj.description[:50] + "...")
            if len(obj.description) > 50
            else obj.description
        )

    short_description.short_description = "Description"
