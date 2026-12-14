from django.urls import path

from api.addition.views import AdnetImpressionTrackerAPIView


urlpatterns = [
    path('impression_api', AdnetImpressionTrackerAPIView.as_view(), name='impression_api'),

]