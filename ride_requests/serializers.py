from rest_framework import serializers

from ride_requests.models import RideRequest
from profiles.models import Profile


class RideRequestSerializer(serializers.ModelSerializer):
    passenger_id = serializers.IntegerField(read_only=True)

    passenger_name = serializers.SerializerMethodField()
    passenger_image = serializers.SerializerMethodField()
    passenger_gender = serializers.SerializerMethodField()

    driver_id = serializers.IntegerField(
        source="journey.driver_id",
        read_only=True,
    )
    driver_name = serializers.SerializerMethodField()

    journey_origin = serializers.CharField(
        source="journey.origin",
        read_only=True,
    )
    journey_destination = serializers.CharField(
        source="journey.destination",
        read_only=True,
    )
    journey_departure_time = serializers.DateTimeField(
        source="journey.departure_time",
        read_only=True,
    )

    class Meta:
        model = RideRequest
        fields = (
            "id",
            "journey",
            "passenger_id",
            "passenger_name",
            "passenger_image",
            "passenger_gender",
            "driver_id",
            "driver_name",
            "journey_origin",
            "journey_destination",
            "journey_departure_time",
            "seats_requested",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "passenger_id",
            "passenger_name",
            "passenger_image",
            "passenger_gender",
            "driver_id",
            "driver_name",
            "journey_origin",
            "journey_destination",
            "journey_departure_time",
            "status",
            "created_at",
            "updated_at",
        )

    def get_passenger_profile(self, obj):
        try:
            return obj.passenger.profile
        except Profile.DoesNotExist:
            return None

    def get_passenger_name(self, obj):
        profile = self.get_passenger_profile(obj)
        return profile.full_name if profile else ""

    def get_passenger_image(self, obj):
        profile = self.get_passenger_profile(obj)
        return profile.profile_image_url if profile else ""

    def get_passenger_gender(self, obj):
        profile = self.get_passenger_profile(obj)
        return profile.gender if profile else ""

    def get_driver_name(self, obj):
        try:
            profile = obj.journey.driver.profile
            return profile.full_name
        except Profile.DoesNotExist:
            return ""
