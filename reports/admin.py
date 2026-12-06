
from django.contrib import admin
from reports.models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "reporter",
        "reported_user",
        "journey",
        "status",
        "created_at",
    )

    search_fields = (
        "reporter__email",
        "reported_user__email",
        "description",
    )

    list_filter = ("status", "created_at")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
