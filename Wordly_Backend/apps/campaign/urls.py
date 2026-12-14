from django.urls import path

from quiz_project.urls import router

from .views import *

router.register(r'adnetwork',AdnetworkViewSet)
router.register(r'campaign',CampaignViewSet)

urlpatterns = [
    path('adnetwork_list/', AdnetworkList.as_view(), name='adnetwork_list'),
    path('adnetwork_create/', AdnetworkCreate.as_view(), name='adnetwork_create'),
    path('adnetwork_update/<int:pk>/', AdnetworkUpdate.as_view(), name='adnetwork_update'),
    path('campaign_list/', CampaignList.as_view(), name='campaign_list'),
    path('campaign_create/', CampaignCreate.as_view(), name='campaign_create'),
    path('campaign_update/<int:pk>/', CampaignUpdate.as_view(), name='campaign_update'),
    path('campaign_delete/<int:pk>/', CampaignDeleteView.as_view(), name='campaign_delete'),

]