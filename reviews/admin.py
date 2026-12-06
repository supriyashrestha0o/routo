
from django.contrib import admin
from reviews.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "reviewer",
        "reviewed_user",
        "journey",
        "rating",
        "created_at",
    )

    search_fields = (
        "reviewer__email",
        "reviewed_user__email",
        "comment",
    )

    list_filter = ("rating", "created_at")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
