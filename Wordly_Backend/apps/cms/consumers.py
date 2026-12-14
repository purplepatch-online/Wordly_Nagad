# apps/cms/consumers.py
import json
from channels.generic.websocket import WebsocketConsumer
from django.contrib.auth.models import User
from django.utils.timezone import now
from asgiref.sync import async_to_sync

class ActiveUsersConsumer(WebsocketConsumer):
    def connect(self):
        self.accept()
        async_to_sync(self.channel_layer.group_add)(
            "active_users",
            self.channel_name
        )
        self.send_active_users_count()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            "active_users",
            self.channel_name
        )

    def send_active_users_count(self):
        current_date = now().date()
        active_user_count = User.objects.filter(last_login__date=current_date).count()
        self.send(text_data=json.dumps({
            'active_user_count': active_user_count
        }))

    def user_logged_in(self, event):
        self.send_active_users_count()
