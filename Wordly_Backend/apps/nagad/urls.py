from django.urls import path

from . import views

urlpatterns = [
    # Same URLs the Wordly site already calls for bKash, now backed by Nagad.
    path('wordly/subscription/create/', views.SubscribeCreate.as_view(), name='nagad_subscription_create'),
    path('wordly/subscription/cancel/', views.SubscriptionCancel.as_view(), name='nagad_subscription_cancel'),
    # Wordly's Nagad callback: give Nagad https://<wordly-backend>/wordly/nagad/callback
    path('wordly/nagad/callback', views.NagadCallback.as_view(), name='wordly_nagad_callback'),
    path('wordly/nagad/callback/', views.NagadCallback.as_view()),
    # older form, kept so a consent started with it still comes back
    path('nagad/callback', views.NagadCallback.as_view(), name='nagad_callback'),
    path('nagad/callback/', views.NagadCallback.as_view()),
    path('nagad/status/', views.SubscriptionStatus.as_view(), name='nagad_status'),
    path('nagad/jobs/<str:name>/', views.RunJob.as_view(), name='nagad_job'),
    path('api/otp/send/', views.OtpSend.as_view(), name='otp_send'),
    path('api/otp/verify/', views.OtpVerify.as_view(), name='otp_verify'),
    # Logging in without a code is closed: the site uses api/otp/send + api/otp/verify.
    path('api/login/', views.LoginWithoutOtp.as_view(), name='login_without_otp'),
    path('api/login_platform/', views.LoginWithoutOtp.as_view(), name='login_platform_without_otp'),
]
