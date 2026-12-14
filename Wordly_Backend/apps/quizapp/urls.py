from django.urls import path

from quiz_project.urls import router
from apps.quizapp.views import *

urlpatterns = [
    path('promoList/', promoList.as_view(), name='promoList'),
    path('QuizPlaySummeryUpdate/', QuizPlaySummeryUpdate.as_view(), name='QuizPlaySummeryUpdate'),
    path('profileSummeryOneApi/', ProfileSummeryAPIOne.as_view(), name='profileSummeryOneApi'),
    path('paymentHistotyApi/', PaymentHistoryofUsers.as_view(), name='paymentHistotyApi'),
    path('profileSummeryTwoApi/', ProfileSummeryAPITWO.as_view(), name='profileSummeryTwoApi'),
    path('weeklyRefRecord/', WeeklyRefRecordAPI.as_view(), name='weeklyRefRecord'),
    path('referalHistory/', WeeklyRefHistoryAPI.as_view(), name='referalHistory'),
    path('special-promo-codes/', SpecialPromoCodeAPIView.as_view(), name='special-promo-codes'),
]


