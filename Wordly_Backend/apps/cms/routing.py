# apps/cms/routing.py
from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/active_users/', consumers.ActiveUsersConsumer.as_asgi()),
]
