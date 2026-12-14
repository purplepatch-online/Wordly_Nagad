"""Wordly subscription URLs that are not tied to a payment gateway.

Subscribe, cancel, the Nagad callback and status live in apps.nagad.urls.
"""
from django.urls import path

from . import views

urlpatterns = [
    path('service_types/', views.SubscriptionServiceTypesView.as_view(), name='service_types'),
    path('subscription/send_passback/', views.SendPassback.as_view(), name='send_passback'),
    path('subscription/send_window_passback/', views.SendWindowPassback.as_view(), name='send_window_passback'),
]
