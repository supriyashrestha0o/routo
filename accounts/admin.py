
from django.contrib import admin
from .models import RouteUser, BlockedFirebaseIdentity


@admin.register(RouteUser)
class RouteUserAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "email",
        "firebase_uid",
        "created_at",
    )
    search_fields = ("email", "firebase_uid")
    readonly_fields = ("firebase_uid", "created_at", "updated_at")
    ordering = ("-created_at",)


@admin.register(BlockedFirebaseIdentity)
class BlockedFirebaseIdentityAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "firebase_uid",
        "email",
        "reason",
        "created_at",
    )
    search_fields = ("firebase_uid", "email", "reason")
    readonly_fields = ("firebase_uid", "created_at")
    ordering = ("-created_at",)
