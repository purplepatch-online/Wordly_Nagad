from django.urls import path

from api.postback.views import PostbackAPIView
from quiz_project.urls import router, router2
from .sync import ActivityLogSync
from .views import (TopWinnerData,TopMemoryMatchWinnerData, DailyWinnerData, PlayerRawData, WeeklyWinnerData, WinnerAPIView, PlayerDataViews, ActivityLogViewSet, ActivityDataViews, ActivityAndCampaignAPIView, \
    SyncWinnerData, RedeemDetailsAPIView, PostbackDataViews, TournamentWinnerView, TournamentWinnerAPIView, \
    RevenueAPIView, RevenueReportView, WinnerUpdateView, WinnerViewSet, SubscriptionListView, PlayerDetailListView, \
    PlayersFinViews, SyncRevenueReportAPI, PostbackDataViewsApi, RevenueReportMailAPI, SyncUpdateAll, \
    CloneRevenueReportMailAPI, SyncRevenueReportAPINew, WeeklyRevenueAPIView, RedeemReportView, RedeemPointHolders, \
    PlayerDisbursmentData, PlayerDisbursmentApi, CampaignReportViewSet, CampaignReport, ArpuRevenueViewSet, \
    RevenueArpuReport, ChurnReportAPIView, ChurnedUsersReportView, PostbackGraphView, ChurnReportNewApi, \
    NewChurnReportView, ChurnGraphView, EarningFromChurn, PlayerSurveyOnChurn, UserActivityChurnAPI, ChurnSummaryApi, \
    ChurnMailReportAPI, RevenueGraphView, GrowthReportView, GrowthAPIView, WinnerInsightGrowthAPIView, \
    WinnerInsightGrowthReportView, NewPostbackAPIView, NewPostbackView, UserGrowthGraphView, WinnerInsightGraphView, \
    UserPaymentHistoryAPIView, UserPaymentHistoryView, CashbackReportAPIView, CashbackReportView, \
    RevenueNDataReportView, RevenueNDataReportMailAPI, WeeklyRevenueNDataReportView, \
                    CMSNewWordlyRevenueMailAPI, CMSRenewWordlyRevenueMailAPI)

router.register(r'activity_log',ActivityLogViewSet)
router2.register(r'redeem_details',ActivityLogViewSet)
router.register(r'winner_api',WinnerViewSet)
router.register(r'campaign_report',CampaignReportViewSet)
router.register(r'arpu_report',ArpuRevenueViewSet)
router.register(r'churnReportNew', ChurnReportNewApi, basename='churnreportnew')
router.register(r'churnSummary', ChurnSummaryApi, basename='churnSummary')
router.register(r'earningFromChurn', EarningFromChurn, basename='earningFromChurn')
router.register(r'playerSurveyOnChurn', PlayerSurveyOnChurn, basename='playerSurveyOnChurn')
router.register(r'userActivityChurn', UserActivityChurnAPI, basename='userActivityChurn')



urlpatterns = [
    path('player-data/', PlayerDataViews.as_view(), name='playerdata-report'),
    path('disbursment-data/', PlayerDisbursmentData.as_view(), name='disbursment-data'),
    path('disbursment-api/', PlayerDisbursmentApi.as_view(), name='disbursment-api'),
    path('winner-api/', WinnerAPIView.as_view(), name='winner-api'),
    path('activity-data/', ActivityDataViews.as_view(), name='activity-report'),
    # user activity report
    path('activity-campaign-api/', ActivityAndCampaignAPIView.as_view(), name='acitivity-campaign-api'),
    # path('activity-api/', ActivityAPIView.as_view(), name='activity-api'),
    path('sync-winner-data/', SyncWinnerData.as_view(), name='sync-winner-data'),
    path('redeem_detail/', RedeemDetailsAPIView.as_view(), name='redeem-detail-report'),

    path('postback_report/', PostbackDataViews.as_view(), name='postback_report'),
    path('postback_sp_api/', PostbackAPIView.as_view(), name='postback_sp_api'),
    path('postback_report_api/', PostbackDataViewsApi.as_view(), name='postback_report_api'),

    path('tournament_winner/', TournamentWinnerView.as_view(), name='tournament_winner'),
    path('tournament_winner_api/', TournamentWinnerAPIView.as_view(), name='tournament_winner_api'),

    path('revenue/', RevenueReportView.as_view(), name='revenue'),
    path('growthReport/', GrowthReportView.as_view(), name='growthReport'),
    path('winnerInsightGrowthReport/', WinnerInsightGrowthReportView.as_view(), name='winnerInsightGrowthReport'),
    path('revenue_api/', RevenueAPIView.as_view(), name='revenue_api'),
    path('growth_api/', GrowthAPIView.as_view(), name='growth_api'),
    path('winnerInsightGrowthApi/', WinnerInsightGrowthAPIView.as_view(), name='winnerInsightGrowthApi'),
    path('revenue_mail_api/', RevenueReportMailAPI.as_view(), name='revenue_mail_api'),
    path('churnMailReport/', ChurnMailReportAPI.as_view(), name='churnMailReport'),
    path('clone_revenue_mail_api/', CloneRevenueReportMailAPI.as_view(), name='clone_revenue_mail_api'),

    path('winner/<int:pk>/update/', WinnerUpdateView.as_view(), name='winner_update'),
    path('subscriptions/<str:msisdn>/', SubscriptionListView.as_view(), name='subscription_detail'),
    path('playerDetail/<str:msisdn>/', PlayerDetailListView.as_view(), name='playerDetail'),

    path('players_findata/', PlayersFinViews.as_view(), name='players_findata'),
    path('sync_revenue_report_old/', SyncRevenueReportAPI.as_view(), name='sync_revenue_report_old'),
    path('sync_revenue_report/', SyncRevenueReportAPINew.as_view(), name='sync_revenue_report'),
    path('sync_revenue_report_all/', SyncUpdateAll.as_view(), name='sync_revenue_report_all'),

    path('weekly_revenue_mail_api/', WeeklyRevenueAPIView.as_view(), name='weekly_revenue_mail_api'),

    path('redeemed_point_holders/', RedeemReportView.as_view(), name='redeemed_point_holders'),
    path('rp_holders/', RedeemPointHolders.as_view(), name='rp_holders'),
    path('campaignReport/', CampaignReport.as_view(), name='campaignReport'),
    path('revenueArpu/', RevenueArpuReport.as_view(), name='revenueArpu'),
    path('churnReportAPI/', ChurnReportAPIView.as_view(), name='churnReportAPI'),
    path('churnReport/', ChurnedUsersReportView.as_view(), name='churnReport'),
    path('postbackGraph/', PostbackGraphView.as_view(), name='postbackGraph'),
    path('newChurn/', NewChurnReportView.as_view(), name='newChurn'),
    path('newChurnGraph/', ChurnGraphView.as_view(), name='newChurnGraph'),
    path('revenueGraph/', RevenueGraphView.as_view(), name='revenueGraph'),
    path('userGrowthGraph/', UserGrowthGraphView.as_view(), name='userGrowthGraph'),
    path('winnerInsightGraph/', WinnerInsightGraphView.as_view(), name='winnerInsightGraph'),

    # campaign report
    path('newPostbackApi/', NewPostbackAPIView.as_view(), name='newPostbackApi'),
    path('newPostback/', NewPostbackView.as_view(), name='newPostback'),

    path('user-payment-history-api/', UserPaymentHistoryAPIView.as_view(), name='user_payment_history_Api'),
    path('user-payment-history/', UserPaymentHistoryView.as_view(), name='user_payment_history'),

    path('cash-back-report-api/', CashbackReportAPIView.as_view(), name='cashback_report_Api'),
    path('cash-back-report/', CashbackReportView.as_view(), name='cashback_report'),

    path('player-raw-data/', PlayerRawData.as_view(), name='player-raw-data'),
    path('daily-winner-data/', DailyWinnerData.as_view(), name='daily-winner-data'),
    path('weekly-winner-data/', WeeklyWinnerData.as_view(), name='weekly-winner-data'),
    path('top-winner-data/', TopWinnerData.as_view(), name='top-winner-data'),
    path('top-memory-match-winner-data/', TopMemoryMatchWinnerData.as_view(), name='top-memory-match-winner-data'),
    path('activity-log-sync/', ActivityLogSync.as_view(), name='activity-log-sync'),
    path('revenue-n-data/', RevenueNDataReportView.as_view(), name='revenue-n-data'),
    path('revenue_n-data_mail_api/', RevenueNDataReportMailAPI.as_view(), name='revenue_n-data_mail_api'),
    path('weekly-revenue-n-data/', WeeklyRevenueNDataReportView.as_view(), name='weekly-revenue-n-data'),
    path('cms-new-wordly_revenue_mail_api/', CMSNewWordlyRevenueMailAPI.as_view(), name='cms-new-wordly_revenue_mail_api/'),
    path('cms-renew-wordly_revenue_mail_api/', CMSRenewWordlyRevenueMailAPI.as_view(), name='cms-renew-wordly_revenue_mail_api/'),

]
