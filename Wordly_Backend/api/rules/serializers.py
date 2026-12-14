from rest_framework import serializers
from apps.cms.models import Rules

class RulesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rules
        fields = '__all__'