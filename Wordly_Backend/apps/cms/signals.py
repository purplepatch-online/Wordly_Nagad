# apps/cms/signals.py
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.utils.timezone import now
from django.contrib.auth.models import User
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

# @receiver(user_logged_in)
# def count_active_users(sender, request, user, **kwargs):
#     current_date = now().date()
#     active_user_count = User.objects.filter(last_login__date=current_date).count()
#     print(f"Active users today: {active_user_count}")
#
#     # Broadcast to WebSocket
#     channel_layer = get_channel_layer()
#     async_to_sync(channel_layer.group_send)(
#         'active_users',
#         {
#             'type': 'user.logged_in'
#         }
#     )
