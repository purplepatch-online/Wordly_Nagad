from django.urls import path

from apps.mails.views import CampaignReportMailWordly, WeeklyRevenueGrowthAPIView, RevenueGrowthMail

urlpatterns = [
    path('camapignMailApiWordly/', CampaignReportMailWordly.as_view(), name='camapignMailApiWordly'),
    path('weeklyRevenueGrowth/', WeeklyRevenueGrowthAPIView.as_view(), name='weeklyRevenueGrowth'),
    path('weeklyRevenueGrowthMail/', RevenueGrowthMail.as_view(), name='weeklyRevenueGrowthMail'),
]