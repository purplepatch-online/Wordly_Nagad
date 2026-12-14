from rest_framework import serializers

from apps.webhook.models import WebHook


class WebHookSerializer(serializers.ModelSerializer):
    class Meta:
        fields = '__all__'
        model = WebHook
