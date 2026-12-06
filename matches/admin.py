
from django.contrib import admin
from .models import Match


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "passenger",
        "journey",
        "ride_request",
        "created_at",
    )

    search_fields = (
        "passenger__email",
        "passenger__firebase_uid",
    )

    list_filter = ("created_at",)
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
