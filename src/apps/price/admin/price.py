from django.contrib import admin

from ..models import PriceList


@admin.register(PriceList)
class PriceListAdmin(admin.ModelAdmin):
    list_display = (
        "course",
        "price",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_active", 'course', "created_at")
    search_fields = ("course",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")

    def category_name(self, obj):
        return obj.category.name

    category_name.short_description = "Category Name"

    def category_price(self, obj):
        return getattr(obj.category, "price", "-")

    category_price.short_description = "Category Price"
