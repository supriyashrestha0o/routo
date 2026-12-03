
from django.urls import path

from matches.views import (
    MatchListView,
    SuggestedJourneyListView,
    SuggestedPassengerListView,
)

urlpatterns = [
    path(
        "",
        MatchListView.as_view(),
        name="my-matches",
    ),
    path(
        "suggestions/",
        SuggestedJourneyListView.as_view(),
        name="suggested-journeys",
    ),
    path(
        "passengers/",
        SuggestedPassengerListView.as_view(),
        name="suggested-passengers",
    ),
]
