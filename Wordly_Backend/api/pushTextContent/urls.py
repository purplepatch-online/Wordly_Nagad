from django.urls import path
from api.postback.views import PostbackAPIView
from api.pushTextContent.views import SendSMSAPIView, SendSMSView, SendRenewFailedSMSAPIView, SendRenewFailedSMSView

urlpatterns = [
    path('pushTextApi/', SendSMSAPIView.as_view(), name='pushTextApi'),
    path('pushTextView/', SendSMSView.as_view(), name='pushTextView'),
    # path('pushTextCreateView/', SendSMCreateView.as_view(), name='pushTextCreateView'),
    path('pushRenewFailedTextApi/', SendRenewFailedSMSAPIView.as_view(), name='pushRenewFailedTextApi'),
    path('pushRenewFailedTextView/', SendRenewFailedSMSView.as_view(), name='pushRenewFailedTextView'),

]
