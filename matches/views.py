from datetime import timedelta

from django.utils import timezone
from rest_framework import generics
from rest_framework.exceptions import ValidationError

from journeys.models import Journey, PassengerTravelPreference
from matches.models import Match
from matches.serializers import (
    MatchSerializer,
    SuggestedJourneySerializer,
    SuggestedPassengerSerializer,
)
from ride_requests.models import RideRequest


class MatchListView(generics.ListAPIView):
    """Return confirmed matches for the logged-in user."""

    serializer_class = MatchSerializer

    def get_queryset(self):
        user = self.request.user

        return (
            Match.objects.filter(passenger=user)
            | Match.objects.filter(journey__driver=user)
        ).select_related(
            "journey",
            "passenger",
            "ride_request",
        ).order_by("-created_at")


class SuggestedJourneyListView(generics.ListAPIView):
    """Return available journeys matching passenger preferences."""

    serializer_class = SuggestedJourneySerializer

    def get_queryset(self):
        user = self.request.user

        try:
            preference = user.travel_preference
        except PassengerTravelPreference.DoesNotExist:
            raise ValidationError({
                "detail": "Please set your travel preference first."
            })

        now = timezone.now()

        start_time = preference.departure_time - timedelta(hours=1)
        end_time = preference.departure_time + timedelta(hours=1)

        journeys = Journey.objects.select_related(
            "driver",
            "driver__profile",
            "driver__vehicle",
        ).filter(
            status=Journey.Status.OPEN,
            departure_time__gt=now,
            available_seats__gt=0,
            origin__iexact=preference.origin.strip(),
            destination__iexact=preference.destination.strip(),
            departure_time__range=(start_time, end_time),
        ).exclude(
            driver=user,
        )

        # Do not show journeys the passenger has already requested.
        previous_requests = RideRequest.objects.filter(
            passenger=user,
        ).values("journey_id")

        return journeys.exclude(
            pk__in=previous_requests,
        ).order_by("departure_time")


class SuggestedPassengerListView(generics.ListAPIView):
    """Return matching passengers who have not already requested a ride."""

    serializer_class = SuggestedPassengerSerializer

    def get_queryset(self):
        user = self.request.user

        journeys = Journey.objects.filter(
            driver=user,
            status=Journey.Status.OPEN,
            departure_time__gt=timezone.now(),
            available_seats__gt=0,
        )

        if not journeys.exists():
            return PassengerTravelPreference.objects.none()

        matching_preferences = PassengerTravelPreference.objects.none()

        for journey in journeys:
            start_time = journey.departure_time - timedelta(hours=1)
            end_time = journey.departure_time + timedelta(hours=1)

            matching_preferences |= PassengerTravelPreference.objects.filter(
                origin__iexact=journey.origin.strip(),
                destination__iexact=journey.destination.strip(),
                departure_time__range=(start_time, end_time),
            ).exclude(user=user)

        # Do not show passengers who have already requested one of this
        # driver's journeys as new suggestions.
        existing_requests = RideRequest.objects.filter(
            journey__driver=user,
        ).values("passenger_id")

        return matching_preferences.exclude(
            user_id__in=existing_requests,
        ).select_related(
            "user",
            "user__profile",
        ).order_by("departure_time").distinct()
