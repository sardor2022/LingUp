from django.contrib import admin

from ..models import CategoryRating


@admin.register(CategoryRating)
class CategoryRatingAdmin(admin.ModelAdmin):
    list_display = (
        "category",
        "rating",
        "user",
        "short_description",
        "created_at",
        "updated_at",
    )
    list_filter = ("rating", "category", "created_at")
    search_fields = ("category__name", "user__email", "description")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")

    def short_description(self, obj):
        return (
            (obj.description[:50] + "...")
            if len(obj.description) > 50
            else obj.description
        )

    short_description.short_description = "Description"
