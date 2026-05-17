from django.contrib import admin

from ..models import Code


@admin.register(Code)
class CodeAdmin(admin.ModelAdmin):
    list_display = ("code", "user", "expired_time", "is_expired")
    list_filter = ("expired_time",)
    search_fields = ("code", "user__email")
    ordering = ("-expired_time",)
    readonly_fields = ("expired_time",)

    def is_expired(self, obj):
        from django.utils import timezone

        return obj.expired_time < timezone.now()

    is_expired.boolean = True
    is_expired.short_description = "Expired?"
