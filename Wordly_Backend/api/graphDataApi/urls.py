from django.urls import path

from api.graphDataApi.views import *

urlpatterns = [
    path('aud_graph/', AudGraphAPIView.as_view(), name='aud_graph_api'),
    path('base_graph/', BaseGraphAPIView.as_view(), name='base_graph_api'),
    path('revenew_graph/', RevenewGraphAPIView.as_view(), name='revenew_graph_api'),

    # path('campaign_graph/', CampaignGraphAPIView.as_view(), name='campaign_graph_api'),

]
