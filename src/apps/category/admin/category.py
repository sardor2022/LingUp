from django.contrib import admin

from ..models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "course",
        "student_count",
        "price",
        "created_at",
        "updated_at",
    )
    list_filter = ("course", "created_at")
    search_fields = ("name", "course__name")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")

    def student_count(self, obj):
        return obj.students.count()

    student_count.short_description = "Students"
