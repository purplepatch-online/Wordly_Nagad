from rest_framework import serializers

from apps.quizapp.models import SpecialPromoCode


class SpecialPromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecialPromoCode
        fields = '__all__'
