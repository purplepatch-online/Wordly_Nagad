from rest_framework import serializers
from apps.quizapp.models import *

class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participant
        fields = '__all__'


class MemoryMatchParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoryMatchParticipant
        fields = '__all__'
