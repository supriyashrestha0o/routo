
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from firebase_admin import messaging

from notifications.models import DeviceToken
from notifications.serializers import DeviceTokenSerializer
from notifications.firebase import get_firebase_app
from ride_requests.models import RideRequest


class DeviceTokenListCreateView(generics.ListCreateAPIView):
    serializer_class = DeviceTokenSerializer

    def get_queryset(self):
        return DeviceToken.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        token = serializer.validated_data["token"]

        instance, _ = DeviceToken.objects.update_or_create(
            token_hash=DeviceToken.hash_token(token),
            defaults={
                "token": token,
                "user": self.request.user,
                "active": True,
                "platform": serializer.validated_data.get("platform", ""),
            },
        )

        serializer.instance = instance


class DeviceTokenDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, token_id):
        DeviceToken.objects.filter(
            pk=token_id,
            user=request.user,
        ).delete()

        return Response({"success": True, "data": None})


class ChatNotificationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ride_request_id = request.data.get("ride_request_id")
        message_text = str(request.data.get("message", "")).strip()

        if not ride_request_id:
            return Response(
                {"detail": "ride_request_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not message_text:
            return Response(
                {"detail": "message is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ride_request = get_object_or_404(
            RideRequest.objects.select_related(
                "passenger",
                "journey__driver",
            ),
            pk=ride_request_id,
        )

        # Only the two participants can send chat notifications.
        if request.user.pk == ride_request.passenger_id:
            recipient = ride_request.journey.driver
        elif request.user.pk == ride_request.journey.driver_id:
            recipient = ride_request.passenger
        else:
            return Response(
                {"detail": "You are not a participant in this ride chat."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if ride_request.status != RideRequest.Status.ACCEPTED:
            return Response(
                {"detail": "Chat notifications require an accepted ride request."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        devices = DeviceToken.objects.filter(
            user=recipient,
            active=True,
        )

        if not devices.exists():
            return Response({
                "success": True,
                "sent": 0,
                "detail": "Recipient has no registered devices.",
            })

        app = get_firebase_app()

        sent = 0
        failed = 0

        for device in devices:
            try:
                notification = messaging.Message(
                    notification=messaging.Notification(
                        title="New Routo chat message",
                        body=message_text[:200],
                    ),
                    data={
                        "type": "chat",
                        "ride_request_id": str(ride_request.pk),
                        "room_id": f"ride_request_{ride_request.pk}",
                    },
                    token=device.token,
                    android=messaging.AndroidConfig(
                        priority="high",
                    ),
                )

                messaging.send(notification, app=app)
                sent += 1

            except Exception as error:
                failed += 1
                print(
                    f"Chat notification failed for device "
                    f"{device.pk}: {error}"
                )

        return Response({
            "success": True,
            "sent": sent,
            "failed": failed,
        })
