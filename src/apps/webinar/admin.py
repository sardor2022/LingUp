# from django.contrib import admin
# from .models import Webinar
#
# @admin.register(Webinar)
# class WebinarAdmin(admin.ModelAdmin):
#     list_display = ('title', 'date', 'is_active', 'created_at', 'updated_at')
#     list_filter = ('is_active', 'date')
#     search_fields = ('title', 'description')
#     date_hierarchy = 'date'
#     ordering = ('-date',)
#     list_editable = ('is_active',)
#     readonly_fields = ('created_at', 'updated_at')
#     fieldsets = (
#         (None, {
#             'fields': ('title', 'description', 'image', 'date', 'is_active')
#         }),
#         ('Timestamps', {
#             'fields': ('created_at', 'updated_at'),
#             'classes': ('collapse',)
#         }),
#     )
#
#     def get_queryset(self, request):
#         return super().get_queryset(request).select_related()