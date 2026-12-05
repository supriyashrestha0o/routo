
from django.urls import path

from notifications.views import (
    ChatNotificationView,
    DeviceTokenDeleteView,
    DeviceTokenListCreateView,
)

urlpatterns = [
    path("devices/", DeviceTokenListCreateView.as_view()),
    path("devices/<int:token_id>/", DeviceTokenDeleteView.as_view()),
    path("chat/", ChatNotificationView.as_view()),
]
