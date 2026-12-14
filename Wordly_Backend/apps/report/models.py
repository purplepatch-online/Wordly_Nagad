from django.contrib.auth.models import User
from django.db import models

from apps.cms.models import Rules, Company

# Create your models here.

WINNER_STATUS = (
    (0, 'Pending'),
    (1, 'Unreachable'),
    (2, 'Done'),
    (3, 'Not Eligible'),
)


class Winner(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.IntegerField(default=None)
    date = models.DateField(null=True, blank=True)
    time_taken = models.IntegerField(default=None)
    round_number = models.IntegerField(default=None)
    score = models.IntegerField(default=None)
    winner = models.IntegerField(default=None)
    isPrizeGiven = models.BooleanField(default=False, null=True, blank=True)
    prizeDetails = models.TextField(null=True, blank=True)
    prizeGivenDate = models.DateField(blank=True, null=True)
    prizeAmount = models.IntegerField(default=0, null=True, blank=True)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    status = models.IntegerField(choices=WINNER_STATUS, default=0)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.msisdn}"

    class Meta:
        permissions = [
            ("view_player_fin", "Can view player fin")
        ]


class FollowupLog(models.Model):
    winner = models.ForeignKey(Winner, on_delete=models.CASCADE, default=None, null=True, blank=True)
    isPrizeGiven = models.IntegerField(default=None, null=True, blank=True)
    prizeDetails = models.TextField(null=True, blank=True)
    prizeGivenDate = models.DateField(blank=True, null=True)
    message = models.TextField(null=True, blank=True, default='')
    status = models.IntegerField(choices=WINNER_STATUS, default=0)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)


class ActivityLog(models.Model):
    msisdn = models.IntegerField(default=None, blank=True, null=True)
    date = models.DateField(null=True, blank=True)
    source_url = models.URLField(default=None, blank=True, null=True,max_length=5000)
    page_name = models.TextField(null=True, blank=True)
    cid = models.TextField(default=None, null=True, blank=True)
    useragent = models.TextField(null=True, blank=True)
    count = models.IntegerField(default=None, blank=True, null=True)
    ip = models.CharField(null=True, blank=True,max_length=50)
    company = models.IntegerField(default=None, blank=True, null=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return f"{self.msisdn} - {self.page_name}"


class RevenueReport(models.Model):
    date = models.DateField(null=True, blank=True)
    SuccessPayment30 = models.IntegerField(default=0)
    SuccessPayment = models.IntegerField(default=0)
    SuccessPayment20 = models.IntegerField(default=0)
    OneTimePurchase5 = models.IntegerField(default=0)
    OrganicSuccessPayment = models.IntegerField(default=0)
    FailedPayment = models.IntegerField(default=0)
    SubscriptionFailedPayment = models.IntegerField(default=0)
    RenewFailedPayment = models.IntegerField(default=0)
    PaymentRefund = models.IntegerField(default=0)
    Subscription = models.IntegerField(default=0)
    UnpaidSubscription = models.IntegerField(default=0)
    OrganicSubscription = models.IntegerField(default=0)
    PaidSubscription = models.IntegerField(default=0)
    OrganicPaidSubscription = models.IntegerField(default=0)
    RenewPayment = models.IntegerField(default=0)
    OrganicRenewPayment = models.IntegerField(default=0)
    Churn = models.IntegerField(default=0)
    PaidChurn = models.IntegerField(default=0)
    UnpaidChurn = models.IntegerField(default=0)
    OrganicChurn = models.IntegerField(default=0)
    OpeningBase = models.IntegerField(default=0)
    ClosingBase = models.IntegerField(default=0)
    PaidBase = models.IntegerField(default=0)
    OrganicPaidBase = models.IntegerField(default=0)
    OrganicBase = models.IntegerField(default=0)
    PaidBaseChange = models.IntegerField(default=0)
    ServiceType = models.CharField(max_length=100,default='Daily')
    portal = models.IntegerField(default=0)



class WeeklyRevenueData(models.Model):
    title = models.CharField(max_length=255)
    portal = models.IntegerField()
    # serviceType = models.IntegerField(default=0)
    service = models.CharField(default='aria', max_length=20)
    sdate = models.DateField()
    edate = models.DateField()
    revenue_20tk = models.IntegerField()
    revenue_30tk = models.IntegerField()
    revenue = models.IntegerField(default=0)
    revenueGrowth = models.CharField(default=0, max_length=200)
    closingBase = models.IntegerField(default=0)
    userGrowth = models.IntegerField(default=0)
    paidBase = models.IntegerField(default=0)
    arpuOnClosingbase = models.IntegerField(null=True, default=0)
    arpuOnPaidbase = models.IntegerField(null=True,default=0)
    PaidSubscription = models.IntegerField(default=0)
    RenewPayment = models.IntegerField(default=0)
    paidUserPerctg = models.IntegerField(default=0)
    UnpaidUserPerctg = models.IntegerField(default=0)
    # unpaidToPaidConversionRate = models.IntegerField(default=0)





class DisbursmentData(models.Model):
    user_id = models.IntegerField(default=0)
    max_score = models.IntegerField(default=0)
    min_time = models.IntegerField(default=0)
    play_date = models.DateField(null=True, blank=True)
    msisdn = models.CharField(max_length=15, default='')
    cashDisbursment = models.IntegerField(default=0)
    # totalPlayer = models.IntegerField(default=0)

    class Meta:
        db_table = 'disbursment_data'
        ordering = ['play_date']
        unique_together = (('user_id', 'play_date'),)  # Unique constraint

    def __str__(self):
        return f"User: {self.user_id}, Score: {self.max_score}, Date: {self.play_date}"

class DailyWinner(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    user_rank = models.IntegerField()
    msisdn = models.CharField(max_length=20)
    score = models.IntegerField()
    time_taken = models.FloatField()
    round_number = models.IntegerField()
    date = models.DateField()
    event_id = models.IntegerField()
    win = models.BooleanField()
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    payer = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    payment_status = models.CharField(max_length=20)

    def __str__(self):
        return f"User: {self.username}, Rank: {self.user_rank}"


class WeeklyWinner(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    user_rank = models.IntegerField()
    msisdn = models.CharField(max_length=20)
    score = models.IntegerField()
    time_taken = models.FloatField()
    event_id = models.IntegerField()
    win = models.BooleanField()
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    payer = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    payment_status = models.CharField(max_length=20)

    class Meta:
        db_table = 'report_weeklywinner'  # Map the model to the correct table



class DailySubscriptionCheck(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subscription_id = models.IntegerField()
    subscription_request_id = models.CharField(max_length=100, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payer = models.CharField(max_length=100, null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)
    service_type = models.CharField(max_length=50, null=True, blank=True)
    date = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'subscription_id', 'date')
        indexes = [
            models.Index(fields=['date']),
        ]


class NewlyJoinedPaidUser(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    username = models.CharField(max_length=255)
    date_joined = models.DateField()
    subscription_id = models.CharField(max_length=255)
    payer = models.CharField(max_length=255)
    service_type = models.CharField(max_length=255)
    status = models.CharField(max_length=50)
    payment_date = models.DateField()

    def __str__(self):
        return f"{self.username} - {self.payment_date}"

    class Meta:
        verbose_name = "Newly Joined Paid User"
        verbose_name_plural = "Newly Joined Paid Users"
        unique_together = ['user', 'subscription_id', 'payment_date']

class PaymentHistory(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    serviceType = models.CharField(max_length=255)
    subscriptionID = models.CharField(max_length=255)
    subscriptionRequestId = models.CharField(max_length=255)
    # amount = models.DecimalField(max_digits=10, decimal_places=2)
    payer = models.CharField(max_length=255)
    status_field = models.CharField(max_length=50)
    paymentStatus = models.CharField(max_length=50)
    dueDate = models.DateField()
    timestamp = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PaymentHistory {self.id} - {self.user.username}"

class SucceededPaymentHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="succeeded_payments")
    username = models.CharField(max_length=255)
    service_type = models.CharField(max_length=255, null=True, blank=True)
    subscription_id = models.CharField(max_length=255, null=True, blank=True)
    subscription_request_id = models.CharField(max_length=255, null=True, blank=True)
    amount = models.IntegerField()
    payer = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=50, null=True, blank=True)
    payment_status = models.CharField(max_length=50, default="NA")
    payment_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} - {self.payment_date} - {self.payment_status}"



class DailySummary(models.Model):
    msisdn = models.CharField(max_length=20)
    entry_count = models.IntegerField()
    total_score = models.IntegerField()
    total_time_taken = models.IntegerField()
    rank = models.IntegerField()
    winAmount = models.IntegerField()
    payer = models.CharField(max_length=100)
    endDate = models.DateField(default="2024-01-01")
    pushFlag = models.BooleanField(default=False)


class TenTkWinner(models.Model):
    msisdn = models.CharField(max_length=20)
    paymentStatus = models.CharField(max_length=20)
    payer = models.CharField(max_length=100)
    # date = models.DateField()
    winAmount = models.IntegerField()
    endDate = models.DateField(default="2024-01-01")
    pushFlag = models.BooleanField(default=False)

class DailyWinnerSummery(models.Model):
    msisdn = models.CharField(max_length=11)
    entry_count = models.IntegerField()
    total_score = models.IntegerField()
    total_time_taken = models.FloatField()
    rank = models.IntegerField()
    winAmount = models.IntegerField()
    payer = models.CharField(max_length=11)
    startDate = models.DateField(default="2024-01-01")
    endDate = models.DateField(default="2024-01-01")


class ReferHistory(models.Model):
    referee_id = models.IntegerField()
    referral_user_id = models.IntegerField()
    amount = models.IntegerField()
    referee_username = models.CharField(max_length=11)
    referral_username = models.CharField(max_length=11)
    referee_payer = models.CharField(max_length=12)
    refer_user_payer = models.CharField(max_length=12)
    p1_date = models.DateField(default="2024-01-01")
    p2_date = models.DateField(default="2024-01-01")
    created_at = models.DateField(default="2024-01-01")
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)

class InsertEventDailyWinner(models.Model):
    msisdn = models.CharField(max_length=11)
    score = models.IntegerField()
    time_taken = models.FloatField()
    round_number = models.IntegerField()
    date = models.DateField(default="2024-01-01")
    event_id = models.IntegerField()
    paymentStatus = models.CharField(max_length=20)
    payer = models.CharField(max_length=11)
    amount = models.IntegerField()
    serviceType = models.CharField(max_length=11)
    rank = models.IntegerField()
    winAmount = models.IntegerField(default=0)



class InsertEventWordlyWinner(models.Model):
    msisdn = models.CharField(max_length=11)
    score = models.IntegerField()
    time_taken = models.FloatField()
    round_number = models.IntegerField()
    date = models.DateField(default="2024-01-01")
    event_id = models.IntegerField()
    paymentStatus = models.CharField(max_length=20)
    payer = models.CharField(max_length=11)
    amount = models.IntegerField()
    serviceType = models.CharField(max_length=11)
    rank = models.IntegerField()
    winAmount = models.IntegerField(default=0)


class DailyWinnerForAllEvents(models.Model):
    msisdn = models.CharField(max_length=11)
    score = models.IntegerField()
    time_taken = models.FloatField()
    round_number = models.IntegerField()
    date = models.DateField(default="2024-01-01")
    event_id = models.IntegerField()
    paymentStatus = models.CharField(max_length=20)
    payer = models.CharField(max_length=11)
    amount = models.IntegerField()
    serviceType = models.CharField(max_length=11)
    rank = models.IntegerField()
    winAmount = models.IntegerField(default=0)
    portal = models.IntegerField(default=0)

class growthReport(models.Model):
    weekDuration = models.CharField(max_length=256)
    totalSum = models.IntegerField()
    serviceType = models.CharField(max_length=25, default='Aaaa')
    growth = models.FloatField(default=0.00)
    portal = models.IntegerField(default=0)
    sdate =  models.DateField(default="2024-01-01")
    edate =  models.DateField(default="2024-01-01")


class WinnerInsight(models.Model):
    # date = models.DateField(default="2024-01-01")
    weekDuration = models.CharField(max_length=256, default='ariaa')
    TotalPlayer = models.IntegerField()
    WinnerCount = models.IntegerField()
    winnerPectg = models.FloatField()
    portal = models.IntegerField(default=0)
    serviceType = models.CharField(max_length=25)
    growth = models.FloatField(default=0.00)
    sdate = models.DateField(default="2024-01-01")
    edate = models.DateField(default="2024-01-01")
    uniqueWinnerGrowthPctg = models.FloatField(default=0.00)


class UpdatedWinnerInsight(models.Model):
    title = models.CharField(max_length=255)
    portal = models.IntegerField()
    serviceType = models.CharField(default='aria', max_length=20)
    sdate = models.DateField()
    edate = models.DateField()
    uniquePlayer = models.IntegerField()
    totalWinner = models.IntegerField()
    totalUniqueWinner = models.IntegerField()
    winnerPctg = models.IntegerField(null=True, blank=True)
    growthPctg = models.IntegerField(null=True, blank=True)
    uniqueGrowthPctg = models.IntegerField(null=True, blank=True)

class DailyCharging(models.Model):
    date = models.DateField(null=True, blank=True)
    serviceType = models.CharField(max_length=50, default='Daily')
    portal = models.IntegerField(default=0)
    totalSuccessPayment = models.IntegerField(default=0)
    successPayment40 = models.IntegerField(default=0)
    successPayment35 = models.IntegerField(default=0)
    successPayment30 = models.IntegerField(default=0)
    successPayment25 = models.IntegerField(default=0)
    successPayment20 = models.IntegerField(default=0)
    successPayment5 = models.IntegerField(default=0)
    paidSubscription = models.IntegerField(default=0)
    totalSubscription = models.IntegerField(default=0)
    failedPayment = models.IntegerField(default=0)
    unpaidSubscription = models.IntegerField(default=0)
    churn = models.IntegerField(default=0)
    paidChurn = models.IntegerField(default=0)
    unpaidChurn = models.IntegerField(default=0)
    renewPayment = models.IntegerField(default=0)
    renewFailedPayment = models.IntegerField(default=0)
    paidBase = models.IntegerField(default=0)
    openingBase = models.IntegerField(default=0)
    closingBase = models.IntegerField(default=0)

    class Meta:
        db_table = 'report_dailycharging'
        app_label = 'report'









