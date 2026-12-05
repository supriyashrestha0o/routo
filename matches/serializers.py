
from rest_framework import serializers
from django.utils import timezone

from matches.models import Match
from journeys.models import Journey, PassengerTravelPreference
from profiles.models import Profile, DriverVehicle


class MatchSerializer(serializers.ModelSerializer):
    driver_id = serializers.IntegerField(
        source="journey.driver_id",
        read_only=True,
    )
    passenger_id = serializers.IntegerField(
        source="passenger_id",
        read_only=True,
    )
    driver_name = serializers.SerializerMethodField()
    passenger_name = serializers.SerializerMethodField()
    origin = serializers.CharField(
        source="journey.origin",
        read_only=True,
    )
    destination = serializers.CharField(
        source="journey.destination",
        read_only=True,
    )
    departure_time = serializers.DateTimeField(
        source="journey.departure_time",
        read_only=True,
    )
    seats_requested = serializers.IntegerField(
        source="ride_request.seats_requested",
        read_only=True,
    )
    request_status = serializers.CharField(
        source="ride_request.status",
        read_only=True,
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

    def get_driver_name(self, obj):
        try:
            return obj.journey.driver.profile.full_name
        except Profile.DoesNotExist:
            return ""

    def get_passenger_name(self, obj):
        try:
            return obj.passenger.profile.full_name
        except Profile.DoesNotExist:
            return ""


class SuggestedJourneySerializer(serializers.ModelSerializer):
    driver_name = serializers.SerializerMethodField()
    driver_image = serializers.SerializerMethodField()
    driver_gender = serializers.SerializerMethodField()
    vehicle_type = serializers.SerializerMethodField()
    vehicle_model = serializers.SerializerMethodField()
    vehicle_number = serializers.SerializerMethodField()

    class Meta:
        model = Journey
        fields = (
            "id",
            "driver_id",
            "driver_name",
            "driver_image",
            "driver_gender",
            "vehicle_type",
            "vehicle_model",
            "vehicle_number",
            "origin",
            "destination",
            "departure_time",
            "total_seats",
            "available_seats",
            "notes",
            "status",
        )

    def get_profile(self, obj):
        try:
            return obj.driver.profile
        except Profile.DoesNotExist:
            return None

    def get_driver_name(self, obj):
        profile = self.get_profile(obj)
        return profile.full_name if profile else ""

    def get_driver_image(self, obj):
        profile = self.get_profile(obj)
        return profile.profile_image_url if profile else ""

    def get_driver_gender(self, obj):
        profile = self.get_profile(obj)
        return profile.gender if profile else ""

    def get_vehicle(self, obj):
        try:
            return obj.driver.vehicle
        except DriverVehicle.DoesNotExist:
            return None

    def get_vehicle_type(self, obj):
        vehicle = self.get_vehicle(obj)
        return vehicle.vehicle_type if vehicle else ""

    def get_vehicle_model(self, obj):
        vehicle = self.get_vehicle(obj)
        return vehicle.model if vehicle else ""

    def get_vehicle_number(self, obj):
        vehicle = self.get_vehicle(obj)
        return vehicle.vehicle_number if vehicle else ""


class SuggestedPassengerSerializer(serializers.ModelSerializer):
    passenger_id = serializers.IntegerField(
        source="user_id",
        read_only=True,
    )
    journey_id = serializers.SerializerMethodField()
    passenger_name = serializers.SerializerMethodField()
    passenger_image = serializers.SerializerMethodField()
    passenger_gender = serializers.SerializerMethodField()

    class Meta:
        model = PassengerTravelPreference
        fields = (
            "id",
            "journey_id",
            "passenger_id",
            "passenger_name",
            "passenger_image",
            "passenger_gender",
            "origin",
            "destination",
            "departure_time",
            "preference",
        )

    def get_journey_id(self, obj):
        request = self.context.get("request")

        if request is None:
            return None

        journeys = Journey.objects.filter(
            driver=request.user,
            status=Journey.Status.OPEN,
            departure_time__gt=timezone.now(),
            available_seats__gt=0,
            origin__iexact=obj.origin.strip(),
            destination__iexact=obj.destination.strip(),
        )

        matching_journeys = [
            journey
            for journey in journeys
            if abs(
                (journey.departure_time - obj.departure_time).total_seconds()
            ) <= 3600
        ]

        if not matching_journeys:
            return None

        closest_journey = min(
            matching_journeys,
            key=lambda journey: abs(
                (journey.departure_time - obj.departure_time).total_seconds()
            ),
        )

        return closest_journey.pk

    def get_profile(self, obj):
        try:
            return obj.user.profile
        except Profile.DoesNotExist:
            return None

    def get_passenger_name(self, obj):
        profile = self.get_profile(obj)
        return profile.full_name if profile else ""

    def get_passenger_image(self, obj):
        profile = self.get_profile(obj)
        return profile.profile_image_url if profile else ""

    def get_passenger_gender(self, obj):
        profile = self.get_profile(obj)
        return profile.gender if profile else ""
