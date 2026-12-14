from django.urls import path, include
from rest_framework import routers

from quiz_project.urls import router, router2
from .views import ParticipantProfileViewSet, UpdatePushFlagAPIView, PlayerProfileViewSet, EventHistoryViewSet, \
    EventHisroryAPIView, PlayHisroryAPIView, ParticipantProfileViewSetOnly, PlayingHistoryAPI, UserLeaderBoard, \
    SudokuTierStatusAPIView

router2.register(r'participant_profiles', ParticipantProfileViewSet)
router2.register(r'participant_profile_only', ParticipantProfileViewSetOnly)
router2.register(r'playerProfile', PlayerProfileViewSet)
router2.register(r'eventData', EventHistoryViewSet, basename="eventData")

urlpatterns = [
    path('updatePushFlag/', UpdatePushFlagAPIView.as_view(), name='updatePushFlag'),
    path('eventHistory/', EventHisroryAPIView.as_view(), name='eventHistory'),
    path('playHistory/', PlayHisroryAPIView.as_view(), name='playHistory'),
    path('playing_history/', PlayingHistoryAPI.as_view(), name='playing_history'),
    path('user_leaderboard/', UserLeaderBoard.as_view(), name='user_leaderboard'),
    path('sudokuTiers/', SudokuTierStatusAPIView.as_view(), name='sudoku_tiers'),
]
