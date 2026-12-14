from rest_framework import serializers

from apps.report.models import WeeklyRevenueData


class RevenueReportGraphSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyRevenueData
        fields = '__all__'
