from rest_framework import serializers
from apps.quizapp.models import ParticipantDetail, RedeemDetails


class RedeemedCodeSerializer(serializers.ModelSerializer):
    # referral_username = serializers.CharField(source='referral_user.username', allow_null=True,read_only=True)
    class Meta:
        model = ParticipantDetail
        fields = '__all__'


class RedeemDetailsSerializer(serializers.ModelSerializer):
    referral_username = serializers.CharField(source='referral_user.username',allow_null=True)
    class Meta:
        model = RedeemDetails
        fields = '__all__'