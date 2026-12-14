from django.urls import path
from api.postback.views import PostbackAPIView, NewPostbackAPIView

urlpatterns = [
    path('', PostbackAPIView.as_view(), name='postback_api'),
    path('new/', NewPostbackAPIView.as_view(), name='newPostbackApi'),


]
