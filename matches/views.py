
from datetime import timedelta

from django.db.models import Q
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


def normalize_location(value):
    """Normalize location text for flexible comparison."""
    return " ".join((value or "").strip().lower().split())


class MatchListView(generics.ListAPIView):
    """Return confirmed matches for the logged-in user."""

    serializer_class = MatchSerializer

    def get_queryset(self):
        user = self.request.user

        return (
            Match.objects.filter(
                Q(passenger=user) | Q(journey__driver=user)
            )
            .select_related("journey", "passenger", "ride_request")
            .order_by("-created_at")
            .distinct()
        )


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
            departure_time__range=(start_time, end_time),
        ).exclude(driver=user)

        matching_ids = [
            journey.pk
            for journey in journeys
            if (
                normalize_location(journey.origin)
                == normalize_location(preference.origin)
                and normalize_location(journey.destination)
                == normalize_location(preference.destination)
            )
        ]

        previous_requests = RideRequest.objects.filter(
            passenger=user,
        ).values_list("journey_id", flat=True)

        return journeys.filter(
            pk__in=matching_ids
        ).exclude(
            pk__in=previous_requests
        ).order_by("departure_time")


class SuggestedPassengerListView(generics.ListAPIView):
    """Return passengers matching the driver's available journeys."""

    serializer_class = SuggestedPassengerSerializer

    def get_queryset(self):
        user = self.request.user
        now = timezone.now()

        journeys = Journey.objects.filter(
            driver=user,
            status=Journey.Status.OPEN,
            departure_time__gt=now,
            available_seats__gt=0,
        )

        if not journeys.exists():
            return PassengerTravelPreference.objects.none()

        preferences = PassengerTravelPreference.objects.select_related(
            "user",
            "user__profile",
        ).exclude(user=user)

        matching_ids = []

        for preference in preferences:
            for journey in journeys:
                time_difference = abs(
                    (journey.departure_time - preference.departure_time)
                    .total_seconds()
                )

                if (
                    normalize_location(journey.origin)
                    == normalize_location(preference.origin)
                    and normalize_location(journey.destination)
                    == normalize_location(preference.destination)
                    and time_difference <= 3600
                ):
                    matching_ids.append(preference.pk)
                    break

        existing_requests = RideRequest.objects.filter(
            journey__driver=user,
        ).values_list("passenger_id", flat=True)

        return preferences.filter(
            pk__in=matching_ids
        ).exclude(
            user_id__in=existing_requests
        ).order_by("departure_time").distinct()
