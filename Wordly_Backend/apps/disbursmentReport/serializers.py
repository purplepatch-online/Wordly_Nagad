from rest_framework import serializers

from apps.report.models import NewlyJoinedPaidUser, ReferHistory, InsertEventDailyWinner, DailyWinnerForAllEvents


class ReferralSerializer(serializers.Serializer):
    referee_id = serializers.IntegerField()
    referral_user_id = serializers.IntegerField()
    amount = serializers.IntegerField()
    referee_username = serializers.CharField()
    referral_username = serializers.CharField()
    referee_payer = serializers.CharField()
    refer_user_payer = serializers.CharField()
    p1_date = serializers.CharField()
    p2_date = serializers.CharField()
    created_at = serializers.DateField()

class DailyWinnerSerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    score = serializers.IntegerField()
    time_taken = serializers.IntegerField()
    round_number = serializers.IntegerField()
    date = serializers.DateField()
    event_id = serializers.IntegerField()
    paymentStatus = serializers.CharField()
    payer = serializers.CharField()
    amount = serializers.FloatField()
    serviceType = serializers.CharField()
    user_rank = serializers.IntegerField()

class WeeklyWinnerSerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    subscription_id = serializers.IntegerField()
    payment_count = serializers.IntegerField()
    payer = serializers.CharField()
    payment_status = serializers.CharField()
    service_type = serializers.CharField()
    total_score = serializers.FloatField()
    total_time_taken = serializers.FloatField()
    user_rank = serializers.IntegerField()

class DailyWinnerSummerySerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    entry_count = serializers.IntegerField()
    winAmount = serializers.IntegerField()
    payer = serializers.CharField()


class WDailyWinnerSummerySerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    entry_count = serializers.IntegerField()
    winAmount = serializers.IntegerField()
    payer = serializers.CharField()
    total_score = serializers.IntegerField()
    total_time = serializers.IntegerField()
    name = serializers.CharField()
    avatar_id = serializers.IntegerField()
    avatar_img = serializers.CharField()


class FivetkWinnerSerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    score = serializers.IntegerField()
    time_taken = serializers.IntegerField()
    round_number = serializers.IntegerField()
    date = serializers.DateField()
    event_id = serializers.IntegerField()
    paymentStatus = serializers.CharField()
    payer = serializers.CharField()
    amount = serializers.FloatField()
    serviceType = serializers.CharField()
    rank = serializers.IntegerField()

class FivetkWinnerSummarySerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    entry_count = serializers.IntegerField()
    total_score = serializers.IntegerField()
    total_time_taken = serializers.IntegerField()
    rank = serializers.IntegerField()
    winAmount = serializers.IntegerField()
    payer = serializers.CharField()

class TentkWinnerSummarySerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    paymentStatus = serializers.CharField()
    payer = serializers.CharField()
    date = serializers.DateField()
    winAmount = serializers.IntegerField()


class ChurnBackSerializer(serializers.Serializer):
    msisdn = serializers.CharField()
    paymentStatus = serializers.CharField()
    payer = serializers.CharField()
    subscriptionDate = serializers.DateField()
    churnDate = serializers.DateField()
    cashBack = serializers.IntegerField()


class ReportNewlyJoinedPaidUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewlyJoinedPaidUser
        fields = '__all__'



class NewPaidUsersForWordlySerializer(serializers.Serializer):
    username = serializers.CharField(max_length=255)
    company_id = serializers.IntegerField()
    status = serializers.CharField(max_length=50)
    payer = serializers.CharField(max_length=255)
    paymentStatus = serializers.CharField(max_length=50)
    serviceType = serializers.CharField(max_length=255)
    created_at = serializers.DateTimeField()


class ReferPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferHistory
        fields = '__all__'

class NewDailyWinnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsertEventDailyWinner
        fields = '__all__'

class DailyWinnerForAllEventsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyWinnerForAllEvents
        fields = '__all__'