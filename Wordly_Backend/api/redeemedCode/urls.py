from django.urls import path
from .views import RedeemCodeAPIView, RedeemDetailsAPIView, RedeemedByView

urlpatterns = [
    path('', RedeemCodeAPIView.as_view(), name='redeemed-api'),
    path('redeem_details/', RedeemDetailsAPIView.as_view(), name='redeem-details-list'),
    path('redeemed-by/', RedeemedByView.as_view(), name='redeemed-by')
]

