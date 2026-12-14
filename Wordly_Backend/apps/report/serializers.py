import datetime

from rest_framework import serializers
from apps.cms.models import Questions
from apps.report.models import Winner, ActivityLog, FollowupLog, RevenueReport, DisbursmentData, DailyWinner, \
    growthReport, WinnerInsight, UpdatedWinnerInsight
from apps.subscription.models import Subscriptions


class winnerSerializer(serializers.ModelSerializer):
    payer = serializers.SerializerMethodField(read_only=True)

    def get_payer(self, obj):
        user = obj.user
        sub = Subscriptions.objects.filter(user=user, status='SUCCEEDED', payer__isnull=False).first()
        if sub:
            return sub.payer
        return ''

    class Meta:
        model = Winner
        fields = '__all__'


class FollowupLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = FollowupLog
        fields = '__all__'


class activitySerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = '__all__'


class RevenueReportSerializer(serializers.ModelSerializer):
    # PaidBaseChange= serializers.SerializerMethodField(read_only=True)
    # def get_PaidBaseChange(self,obj):
    #     print(obj.date)
    #     date = obj.date-datetime.timedelta(days=1)
    #     print(date)
    #     prevRevnue = RevenueReport.objects.filter(date=date).first()
    #     try:
    #         return obj.PaidBase-prevRevnue.PaidBase
    #     except:
    #         return 0
    class Meta:
        model = RevenueReport
        fields = '__all__'
# class PrizeDisbursmentSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = PrizeDisbursment
#         fields = '__all__'

class GrowthReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = growthReport
        fields = '__all__'


class WinnerInsightSerializer(serializers.ModelSerializer):
    class Meta:
        model = WinnerInsight
        fields = '__all__'

class UpdatedWinnerInsightSerializer(serializers.ModelSerializer):
    weekDuration = serializers.SerializerMethodField(allow_null=True, read_only=True)

    def get_weekDuration(self, obj):
        print(obj)
        try:
            return f'{obj.sdate} to {obj.edate}'
        except:
            return 'AAA'

    class Meta:
        model = UpdatedWinnerInsight
        fields = '__all__'

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscriptions
        fields = ['last_payment', 'next_payment', 'paymentStatus', 'created_at']

class DisbursmentDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = DisbursmentData
        fields = '__all__'

class DailyWinnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyWinner
        fields = '__all__'

class CampaignReportSerializer(serializers.Serializer):
    ReportDate = serializers.DateField()
    CampaignName = serializers.CharField()
    TotalSucceedPayment = serializers.IntegerField()
    SucceedPayment20 = serializers.IntegerField()
    SucceedPayment30 = serializers.IntegerField()
    Revenue = serializers.IntegerField()
    Payout = serializers.IntegerField()
    Spent = serializers.IntegerField()
    PaidSubscription = serializers.IntegerField()
    PaidRenewal = serializers.IntegerField()
    TotalFailedPayment = serializers.IntegerField()
    UnpaidSubscription = serializers.IntegerField()
    FailedRenewal = serializers.IntegerField()
    TotalChurn = serializers.IntegerField()

class ArpuReportSerializer(serializers.Serializer):
    serviceType = serializers.CharField()
    portal = serializers.IntegerField()
    TotalSucceedPayment = serializers.IntegerField()
    TotalPaidBase = serializers.IntegerField()
    TotalRenewPayment = serializers.IntegerField()
    TotalSuccessPayment20 = serializers.IntegerField()
    TotalSuccessPayment30 = serializers.IntegerField()
    total30Revenue = serializers.IntegerField()
    total20Revenue = serializers.IntegerField()
    totalRevenue = serializers.IntegerField()
    Arpu = serializers.IntegerField()
    ClosingBase = serializers.IntegerField()



class ChurnSerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    paymentStatus = serializers.CharField()
    company_id = serializers.IntegerField()
    campaign_id = serializers.IntegerField()
    campaignName = serializers.CharField()
    vendor_id = serializers.IntegerField()
    vendorName = serializers.CharField()
    subscriptionId = serializers.CharField()
    subscriptionRequestId = serializers.CharField()
    payment = serializers.CharField()
    amount = serializers.IntegerField()
    totalChargedAmount = serializers.IntegerField()
    subscriptionStatus = serializers.CharField()
    joiningDate = serializers.DateField()
    churnDate = serializers.DateField()
    totallifespan = serializers.IntegerField()
    totalActivityTime = serializers.IntegerField()
    totalWinAmount = serializers.IntegerField()

class ChurnSummarySerializer(serializers.Serializer):
    totalChurnCount = serializers.IntegerField()
    paidChurnCount = serializers.IntegerField()
    unpaidChurnCount = serializers.IntegerField()
    avgLifeSpan = serializers.FloatField()
    avgEarningFromChurnedUsers = serializers.IntegerField()
    AvgPaymentCount = serializers.IntegerField()
    AvgPaymentSuccess = serializers.IntegerField()
    totalActivityTime = serializers.IntegerField()
    Arpu = serializers.IntegerField()



class EarningFromChurnSerializer(serializers.Serializer):
    vendorName = serializers.CharField()
    earningOnLifeSpan = serializers.CharField()


class PlayerSurveyOnChurnSerializer(serializers.Serializer):
    activePlayers = serializers.CharField()
    inactivePlayers = serializers.CharField()


class UserActivityOnChurnSerializer(serializers.Serializer):
    page_name = serializers.CharField()
    page_visit_count = serializers.IntegerField()