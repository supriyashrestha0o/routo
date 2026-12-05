
from rest_framework import serializers

from .models import Match


class MatchSerializer(serializers.ModelSerializer):
    driver_id = serializers.IntegerField(
        source="journey.driver_id",
        read_only=True
    )

    passenger_id = serializers.IntegerField(
        read_only=True
    )

    driver_name = serializers.SerializerMethodField()
    passenger_name = serializers.SerializerMethodField()

    origin = serializers.CharField(
        source="journey.origin",
        read_only=True
    )

    destination = serializers.CharField(
        source="journey.destination",
        read_only=True
    )

    departure_time = serializers.DateTimeField(
        source="journey.departure_time",
        read_only=True
    )

    seats_requested = serializers.IntegerField(
        source="ride_request.seats_requested",
        read_only=True
    )

    request_status = serializers.CharField(
        source="ride_request.status",
        read_only=True
    )

    class Meta:
        model = Match
        fields = (
            "id",
            "ride_request",
            "journey",
            "passenger",
            "driver_id",
            "passenger_id",
            "driver_name",
            "passenger_name",
            "origin",
            "destination",
            "departure_time",
            "seats_requested",
            "request_status",
            "created_at",
        )
        read_only_fields = fields

    def get_driver_name(self, obj):
        return obj.journey.driver.name

    def get_passenger_name(self, obj):
        return obj.passenger.name
