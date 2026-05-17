from django.contrib import admin
from django.utils.html import mark_safe
from .models import Payment, IsConfirmed

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'card_number', 'type')
    search_fields = ('full_name', 'card_number')
    list_filter = ('type',)

@admin.register(IsConfirmed)
class IsConfirmedAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'telegram_username', 'checked', 'image_preview')
    list_filter = ('checked',)
    search_fields = ('full_name', 'phone', 'telegram_username')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.check_image:
            return mark_safe(f'<a href="{obj.check_image.url}" target="_blank"><img src="{obj.check_image.url}" style="max-height: 50px; max-width: 100px;" /></a>')
        return "No Image"

    image_preview.short_description = "Check Screenshot"