from django.urls import path
from api.leaderboard.views import *

urlpatterns = [
    path('leaderboard/', LeaderboardAPIView.as_view(), name='leaderboard_api'),
    path('participantLeaderboard/', UserLeaderboardAPI.as_view(), name="user_leaderboard_api"),
    path('leaderboard/memorymatch/', MemoryMatchLeaderboard.as_view(), name="memorymatch_leaderboard_api"),
    path('winnerlistOld/', WinnerAPIView.as_view(), name='winnerlistOld'),
    path('winnerlistWordly/', WinnerWordlyAPIView.as_view(), name='winnerlistWordly'),
    path('wordlyWeeklyWinner/', WordlyWeeklyWinner.as_view(), name='wordlyWeeklyWinner'),
    path('WordlyCurrentWeekWinner/', WordlyCurrentWeekWinner.as_view(), name='WordlyCurrentWeekWinner'),
    path('wordlyDailyWinner/', WordlyDailyWinner.as_view(), name='wordlyDailyWinner'),
    path('memoryMatchDailyWinner/', DailyMemoryMatchWinnerAPIView.as_view(), name='dailyMemoryMatchWinner'),
    path('memoryMatchWeeklyWinner/', WeeklyMemoryMatchWinnerAPIView.as_view(), name='weeklyMemoryMatchWinner'),
    path('memoryMatchWeeklyWinnerss/', WeeklyMemoryMatchWinnerssAPIView.as_view(), name='memoryMatchWeeklyWinnerss'),
]
