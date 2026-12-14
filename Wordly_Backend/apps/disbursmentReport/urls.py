from django.urls import path

from apps.disbursmentReport.views import (DailyWinnerReport, DailyWinnerViewSet, WeeklyWinnerViewSet,
                                          WeeklyWinnerReport, \
                                          DailyWinnerSummery, DailyWinnerSum, PrizeOnReferral, PrizeReferral,
                                          FiveTkWinnerViewSet, FiveTkReport, \
                                          FiveTkWinnerSummaryViewSet, FiveTkReportSummary, TenTkWinnerSummaryViewSet,
                                          TentkWinnerReport, \
                                          WordlyDailyDisbursmentViews, WordlyDailyWinnerViewSet, WordlyDailySumViews, \
                                          NewlyJoinedPaidUserAPIView, NewlyJoinedPaidUserView, NewPaidUsersForWordly,
                                          ReferPointAPIView, \
                                          NewDailyWinnerAPIView, CallDailyWinnerSP, WDailyWinnerSum, WWeeklyWinner,
                                          AllDailyWinnersAPIView, \
                                          AllDailyWinnersView, AllDailyWinnerSummaryAPIView, AllDailyWinnerSummaryView,
                                          TournamentWinnerApi, \
                                          TournamentWinnerView, TournamentWinnerApiFrontend,
                                          TournamentWinnerApiFrontendYesterday, \
                                          TournamentWinnerUserApiFrontend, TWinnersWithQuizidandMsisdn, \
                                          ChurnBackReport, ChurnBackReportViewSet, MemoryMatchWinnerYesterday, \
                                          WordlyWinnerListYesterday, WordlyWeeklyNWinnerAPIView, WeeklyWinnerAPIView, \
                                          ProcessDailyWinnerAPIView, ProcessWeeklyWinnerAPIView,
                                          ProcessWordlyWinnerAPIView, ProcessMemoryMatchWinnerAPIView, \
                                          ProcessUnpaidDailyWinnerAPIView, ProcessUnpaidWordlyWinnerAPIView,\
                                          ProcessWeeklyWordlyWinnerAPIView, ProcessWeeklyMemoryMatchyWinnerAPIView, \
                                          PlayerRawDataAPIView, DailyWinnerNDataAPIView, \
                                          WeeklyWinnerNDataAPIView, RevenueNDataAPIView, TopMemoryMatchWinnerDataAPIView, \
                                          TopWinnerDataAPIView, GetPaymentBySIdAPIView, ProcessDailyChargingAPIView, \
                                          WeeklyRevenueNDataAPIView, ProcessCronDailyWinnerAPIView, ProcessCronWordlyWinnerAPIView, \
                                          ProcessCronMemoryMatchWinnerAPIView, ProcessCronDailyChargingAPIView, \
                                          ProcessCronUnpaidDailyWinnerAPIView, ProcessCronWeeklyWinnerAPIView,  ProcessCronWeeklyMemoryMatchWinnerAPIView, \
                                          DailyAllWinnerDataAPIView, WeeklyAllWinnerDataAPIView, GetMonthlyCMSRevenueDataAPIView, \
                                          GetMonthlyCMSFinanceRevenueDataAPIView, GetCurrentMonthCMSDashboardDataAPIView, \
                                          GetYesterdayCMSEmailDataAPIView, GetDailyCMSGrowthRevenueDataAPIView, GetPlayerInsightDataAPIView, \
                                          GetWinnerInsightDataAPIView, GetDailyLeaderboardDataAPIView, GetWeeklyLeaderboardDataAPIView, PlayerFreeQuizDataAPIView, \
                                          GetMidWeekLeaderboardDataAPIView, GetUnpaidDailyLeaderboardDataAPIView, GetUserDailyQuizExceptTournamentLeaderboardData, \
                                          WeeklyWinnerByUserNDataAPIView, ProcessCronGameWinnerAPIView, GetUserDailyQuizExceptWordlyLeaderboardData, \
                                          ProcessCronWeeklySudokuWinnerAPIView, UpdateCronSerialNoByEventListAPIView, UpdateCronWeeklySerialNoByEventListAPIView,
                                          UpdateCronWeeklySudokuSerialNoByEventListAPIView, GetReferralCashbackDataAPIView, TopSudokuWinnerDataAPIView,
                                          GetRevenueVerifyDetailsDataAPIView, GetRevenueEmailDataAPIView, GetUserWiseDailyAndWeeklyWinAmountDataAPIView,
                                          GetUserWiseWordlyDailyAndWeeklyWinAmountDataAPIView, WeeklyWinnerReportDataAPIView, GetPayerUserAPIView, UpdateLinkUserAPIView )
from quiz_project.urls import router, router2

router.register(r'daily_winners', DailyWinnerViewSet, basename='daily_winners')
router.register(r'wordly_daily_winners', WordlyDailyWinnerViewSet, basename='wordly_daily_winners')
# router.register(r'wordly_winners', WordlyWinnerViewSet, basename='wordly_winners')
router.register(r'weekly_winners', WeeklyWinnerViewSet, basename='weekly_winners')
router.register(r'daily_winner_summery', DailyWinnerSum, basename='daily_winner_summery')
router.register(r'wordly_winner_summery', WDailyWinnerSum, basename='wordly_winner_summery')
router.register(r'wordly_weekly_winner', WWeeklyWinner, basename='wordly_weekly_winner')
router.register(r'prize_Referral', PrizeReferral, basename='prize_Referral')
router.register(r'fivetk_winner_daily', FiveTkWinnerViewSet, basename='fivetk_winner_daily')
router.register(r'fivetk_winner_summary', FiveTkWinnerSummaryViewSet, basename='fivetk_winner_summary')
router.register(r'tentk_winner', TenTkWinnerSummaryViewSet, basename='tentk_winner')
router.register(r'churn_back', ChurnBackReportViewSet, basename='churn_back')



urlpatterns = [
    path('dailyWinnerReport/', DailyWinnerReport.as_view(), name='dailyWinnerReport'),
    path('weeklyWinnerReport/', WeeklyWinnerReport.as_view(), name='weeklyWinnerReport'),
    path('dailyWinnerSummery/', DailyWinnerSummery.as_view(), name='dailyWinnerSummery'),
    path('prizeOnReferal/', PrizeOnReferral.as_view(), name='prizrOnReferal'),
    path('fivetkReport/', FiveTkReport.as_view(), name='fivetkReport'),
    path('fivetkReportSummery/', FiveTkReportSummary.as_view(), name='fivetkReportSummery'),
    path('tentkWinnerReport/', TentkWinnerReport.as_view(), name='tentkWinnerReport'),
    path('churnBackReport/', ChurnBackReport.as_view(), name='churnBackReport'),
    path('wordlyDaily/', WordlyDailyDisbursmentViews.as_view(), name='wordlyDaily'),
    path('wordlyDailySum/', WordlyDailySumViews.as_view(), name='wordlyDailySum'),
    path('api/newly-joined-paid-users/', NewlyJoinedPaidUserAPIView.as_view(), name='newly_joined_paid_users'),
    path('newpaidusers/', NewlyJoinedPaidUserView.as_view(), name='newpaidusers'),
    path('newPaidUsersForWordly/', NewPaidUsersForWordly.as_view(), name='newPaidUsersForWordly'),
    path('referPointAPI/', ReferPointAPIView.as_view(), name='referPointAPI'),
    path('newDailyWinnerAPI/', NewDailyWinnerAPIView.as_view(), name='newDailyWinnerAPI'),
    path('calldailywinnersp/', CallDailyWinnerSP.as_view(), name='calldailywinnersp'),

    # upgraded
    path('allDailyWinnersApi/', AllDailyWinnersAPIView.as_view(), name='allDailyWinnersApi'),
    path('allDailyWinnerSummaryApi/', AllDailyWinnerSummaryAPIView.as_view(), name='allDailyWinnerSummaryApi'),
    path('allDailyWinners/', AllDailyWinnersView.as_view(), name='allDailyWinners'),
    path('allDailyWinnerSummary/', AllDailyWinnerSummaryView.as_view(), name='allDailyWinnerSummary'),

    path('tournamentWinnerApi/', TournamentWinnerApi.as_view(), name='tournamentWinnerApi'),
    path('tournamentWinnerView/', TournamentWinnerView.as_view(), name='tournamentWinnerView'),

    path('tWinnerApiFrontend/', TournamentWinnerApiFrontend.as_view(), name='tWinnerApiFrontend'),
    path('tWinnerApiFrontendYesterday/', TournamentWinnerApiFrontendYesterday.as_view(),
         name='tWinnerApiFrontendYesterday'),
    path('wordlyWinnerListYesterday/', WordlyWinnerListYesterday.as_view(), name='wordlyWinnerListYesterday'),
    path('memoryMatchWinnerYesterday/', MemoryMatchWinnerYesterday.as_view(), name='memoryMatchWinnerYesterday'),
    path('tWinnerUserDefinedApiFrontend/', TournamentWinnerUserApiFrontend.as_view(),
         name='tWinnerUserDefinedApiFrontend'),
    path('oneStopTWinner/', TWinnersWithQuizidandMsisdn.as_view(), name='oneStopTWinner'),

    path('wordlyWeeklyNWinner/', WordlyWeeklyNWinnerAPIView.as_view(), name='wordlyWeeklyNWinner'),
    path('weeklyWinner/', WeeklyWinnerAPIView.as_view(), name='weeklyWinner'),

    path('processDailyWinner/', ProcessDailyWinnerAPIView.as_view(), name='processDailyWinner'),
    path('processWordlyWinner/', ProcessWordlyWinnerAPIView.as_view(), name='processWordlyWinner'),
    path('processMemoryMatchWinner/', ProcessMemoryMatchWinnerAPIView.as_view(), name='processMemoryMatchWinner'),

    path('processWeeklyWinner/', ProcessWeeklyWinnerAPIView.as_view(), name='processWeeklyWinner'),
    path('processWeeklyWordlyWinner/', ProcessWeeklyWordlyWinnerAPIView.as_view(), name='processWeeklyWordlyWinner'),
    path('processWeeklyMemoryMatchWinner/', ProcessWeeklyMemoryMatchyWinnerAPIView.as_view(), name='processWeeklyMemoryMatchWinner'),

    path('processUnpaidDailyWinner/', ProcessUnpaidDailyWinnerAPIView.as_view(), name='processUnpaidDailyWinner'),
    path('processUnpaidWordlyWinner/', ProcessUnpaidWordlyWinnerAPIView.as_view(), name='processUnpaidWordlyWinner'),

    path('playerRawData/', PlayerRawDataAPIView.as_view(), name='playerRawData'),
    path('dailyWinnerNData/', DailyWinnerNDataAPIView.as_view(), name='dailyWinnerNData'),
    path('weeklyWinnerNData/', WeeklyWinnerNDataAPIView.as_view(), name='weeklyWinnerNData'),
    path('weeklyWinnerReportData/', WeeklyWinnerReportDataAPIView.as_view(), name='weeklyWinnerReportData'),

    path('revenueNData/', RevenueNDataAPIView.as_view(), name='revenueNData'),
    path('topWinnerData/', TopWinnerDataAPIView.as_view(), name='topWinnerData'),
    path('topMemoryMatchWinnerData/', TopMemoryMatchWinnerDataAPIView.as_view(), name='topMemoryMatchWinnerData'),
    path('topSudokuWinnerData/', TopSudokuWinnerDataAPIView.as_view(), name='topSudokuWinnerData'),

    path('getpaymentbysid/', GetPaymentBySIdAPIView.as_view(), name='getpaymentbysid'),
    path('processDailyCharging/', ProcessDailyChargingAPIView.as_view(), name='processDailyCharging'),
    path('weeklyRevenueNData/', WeeklyRevenueNDataAPIView.as_view(), name='weeklyRevenueNData'),
    path('dailyAllWinnerDataAPIView/', DailyAllWinnerDataAPIView.as_view(), name='dailyAllWinnerDataAPIView'),
    path('weeklyAllWinnerDataAPIView/', WeeklyAllWinnerDataAPIView.as_view(), name='weeklyAllWinnerDataAPIView'),

    path('processCronUnpaidDailyWinner/', ProcessCronUnpaidDailyWinnerAPIView.as_view(), name='processCronUnpaidDailyWinner'), # 3 a.m.
    path('processCronDailyWinner/', ProcessCronDailyWinnerAPIView.as_view(), name='processCronDailyWinner'),  # 4.30 a.m.
    path('processCronWordlyWinner/', ProcessCronWordlyWinnerAPIView.as_view(), name='processCronWordlyWinner'), # 4 a.m.
    path('processCronMemoryMatchWinner/', ProcessCronMemoryMatchWinnerAPIView.as_view(), name='processCronMemoryMatchWinner'),  # 4.15 a.m.
    path('processCronGameWinnerAPIView/', ProcessCronGameWinnerAPIView.as_view(), name='processCronGameWinnerAPIView'), # 4.30 a.m.
    path('processCronDailyCharging/', ProcessCronDailyChargingAPIView.as_view(), name='processCronDailyCharging'), # 6.30 a.m.
    path('processCronWeeklyWinner/', ProcessCronWeeklyWinnerAPIView.as_view(), name='processCronWeeklyWinner'), # every Thursday 5.30 a.m.
    path('processCronWeeklyMemoryMatchWinner/', ProcessCronWeeklyMemoryMatchWinnerAPIView.as_view(), name='processCronWeeklyMemoryMatchWinner'), # every Thursday 5.50 a.m.
    path('processCronWeeklySudokuWinner/', ProcessCronWeeklySudokuWinnerAPIView.as_view(), name='processCronWeeklySudokuWinner'), # every Thursday 5.50 a.m.

    path('updateCronSerialNoByEventList/', UpdateCronSerialNoByEventListAPIView.as_view(), name='updateCronSerialNoByEventList'), # 6 a.m.
    path('updateCronWeeklySerialNoByEventList/', UpdateCronWeeklySerialNoByEventListAPIView.as_view(), name='updateCronWeeklySerialNoByEventList'), # 6:15 a.m.
    path('updateCronWeeklySudokuSerialNoByEventList/', UpdateCronWeeklySudokuSerialNoByEventListAPIView.as_view(), name='updateCronWeeklySudokuSerialNoByEventList'), # 6:30 a.m.


    path('getMonthlyCMSRevenueData/', GetMonthlyCMSRevenueDataAPIView.as_view(), name='getMonthlyCMSRevenueData'),
    path('getMonthlyCMSFinanceRevenueData/', GetMonthlyCMSFinanceRevenueDataAPIView.as_view(), name='getMonthlyCMSFinanceRevenueData'),
    path('getCurrentMonthCMSDashboardData/', GetCurrentMonthCMSDashboardDataAPIView.as_view(), name='getCurrentMonthCMSDashboardData'),
    path('getYesterdayCMSEmailData/', GetYesterdayCMSEmailDataAPIView.as_view(), name='getYesterdayCMSEmailData'),
    path('getDailyCMSGrowthRevenueData/', GetDailyCMSGrowthRevenueDataAPIView.as_view(), name='getDailyCMSGrowthRevenueData'),

    path('getPlayerInsightData/', GetPlayerInsightDataAPIView.as_view(), name='getPlayerInsightData'),
    path('getWinnerInsightData/', GetWinnerInsightDataAPIView.as_view(), name='getWinnerInsightData'),

    path('getDailyLeaderboardData/', GetDailyLeaderboardDataAPIView.as_view(), name='getDailyLeaderboardData'),
    path('getWeeklyLeaderboardData/', GetWeeklyLeaderboardDataAPIView.as_view(), name='getWeeklyLeaderboardData'),
    path("playerFreeQuizData/", PlayerFreeQuizDataAPIView.as_view(), name="playerFreeQuizData"),
    path('getMidWeekLeaderboardData/', GetMidWeekLeaderboardDataAPIView.as_view(), name='getMidWeekLeaderboardData'),
    path('getUnpaidDailyLeaderboardData/', GetUnpaidDailyLeaderboardDataAPIView.as_view(), name='getUnpaidDailyLeaderboardData'),
    path('getUserDailyQuizExceptTournamentLeaderboardData/', GetUserDailyQuizExceptTournamentLeaderboardData.as_view(), name='getUserDailyQuizExceptTournamentLeaderboardData'),
    path('weeklyWinnerByUserNData/', WeeklyWinnerByUserNDataAPIView.as_view(), name='weeklyWinnerByUserNData'),
    path('getUserDailyQuizExceptWordlyLeaderboardData/', GetUserDailyQuizExceptWordlyLeaderboardData.as_view(), name='getUserDailyQuizExceptWordlyLeaderboardData'),
    path('getReferralCashbackData/', GetReferralCashbackDataAPIView.as_view(), name='getReferralCashbackData'),
    path('getRevenueVerifyDetailsData/', GetRevenueVerifyDetailsDataAPIView.as_view(), name='getRevenueVerifyDetailsData'),
    path('getRevenueEmailData/', GetRevenueEmailDataAPIView.as_view(), name='getRevenueEmailData'),
    path('user/win-amount/', GetUserWiseDailyAndWeeklyWinAmountDataAPIView.as_view(), name='user-wise-win-amount'),
    path('user/wordly/win-amount/', GetUserWiseWordlyDailyAndWeeklyWinAmountDataAPIView.as_view(), name='user-wise-wordly-win-amount'),
    path("get-payer-user/", GetPayerUserAPIView.as_view(), name="get-payer-user"),
    path("update-link-user/", UpdateLinkUserAPIView.as_view(), name="update-link-user"),
]
