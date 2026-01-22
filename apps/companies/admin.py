from django.contrib import admin
from .models import Company

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "nit", "city", "created_at")
    search_fields = ("name", "nit", "city")
    list_filter = ("city",)
    ordering = ("name",)

    fieldsets = (
        ("Información General", {
            "fields": ("name", "nit", "address", "city", "phone", "email")
        }),
        ("Datos del Sistema", {
            "fields": ("created_at",),
            "classes": ("collapse",)
        }),
    )

    readonly_fields = ("created_at",)
