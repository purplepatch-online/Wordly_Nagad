from rest_framework import serializers
from apps.quizapp.models import ParticipantDetail

class ParticipantProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParticipantDetail
        fields = '__all__'