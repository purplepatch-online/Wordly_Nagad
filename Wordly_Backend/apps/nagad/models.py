"""Nagad Direct Debit subscriptions, OTP login codes and the SMS log.

The rest of Wordly still decides "subscribed / paid" from the bKash-era ledger
(subscription_subscriptions + webhook_webhook). apps.nagad.service writes rows
there for every Nagad event, so existing pages, reports and crons keep working.
"""
from django.contrib.auth.models import User
from django.db import models


class NagadSubscriptionStatus(models.IntegerChoices):
    PENDING_AUTHORIZATION = 1, 'PendingAuthorization'
    ACTIVE = 2, 'Active'
    PAST_DUE = 3, 'PastDue'
    CANCELLED = 4, 'Cancelled'
    EXPIRED = 5, 'Expired'
    FAILED = 6, 'Failed'


class NagadPaymentKind(models.IntegerChoices):
    AUTHORIZATION = 1, 'Authorization'
    CHARGE = 2, 'Charge'


# Named "State" (not "Status") so it never clashes with a payment-status type elsewhere.
class NagadPaymentState(models.IntegerChoices):
    PENDING = 1, 'Pending'
    SUCCEEDED = 2, 'Succeeded'
    FAILED = 3, 'Failed'


class NagadSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='nagad_subscriptions')
    msisdn = models.CharField(max_length=20)
    event_id = models.IntegerField()
    service_type = models.CharField(max_length=50)
    game_name = models.CharField(max_length=100)
    weekly_fee = models.DecimalField(max_digits=10, decimal_places=2)
    nagad_customer_id = models.CharField(max_length=50, db_index=True)
    subscription_request_id = models.CharField(max_length=100, unique=True)
    status = models.IntegerField(choices=NagadSubscriptionStatus.choices,
                                 default=NagadSubscriptionStatus.PENDING_AUTHORIZATION, db_index=True)
    created_at = models.DateTimeField()
    activated_at = models.DateTimeField(null=True, blank=True)
    paid_until = models.DateTimeField(null=True, blank=True)
    next_charge_at = models.DateTimeField(null=True, blank=True, db_index=True)
    reminder_sent_for = models.DateTimeField(null=True, blank=True)
    failed_renewals = models.IntegerField(default=0)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=255, null=True, blank=True)
    # The bKash-era ledger row (subscription_subscriptions) that mirrors this subscription.
    ledger_subscription_id = models.IntegerField(null=True, blank=True)
    # Campaign/attribution data sent by the site with the subscribe request (copied to the ledger row).
    request_data = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = 'NagadSubscriptions'
        indexes = [models.Index(fields=['user', 'event_id', 'status'], name='nagad_sub_user_event_idx')]

    def __str__(self):
        return f'{self.msisdn} {self.service_type} ({self.get_status_display()})'


class NagadPayment(models.Model):
    subscription = models.ForeignKey(NagadSubscription, on_delete=models.CASCADE, related_name='payments')
    kind = models.IntegerField(choices=NagadPaymentKind.choices)
    order_id = models.CharField(max_length=30, unique=True)
    payment_reference_id = models.CharField(max_length=100, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.IntegerField(choices=NagadPaymentState.choices, default=NagadPaymentState.PENDING, db_index=True)
    status_code = models.CharField(max_length=50, null=True, blank=True)
    message = models.CharField(max_length=500, null=True, blank=True)
    nagad_txn_id = models.CharField(max_length=100, null=True, blank=True)
    period_start = models.DateTimeField(null=True, blank=True)
    period_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'NagadPayments'


class NagadToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='nagad_tokens')
    nagad_customer_id = models.CharField(max_length=50, db_index=True)
    protected_token = models.TextField()  # encrypted at rest (apps.nagad.tokens)
    masked_account_no = models.CharField(max_length=30, null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'NagadTokens'


class OtpPurpose(models.IntegerChoices):
    LOGIN = 1, 'Login'


class OtpCode(models.Model):
    phone_number = models.CharField(max_length=20, db_index=True)
    purpose = models.IntegerField(choices=OtpPurpose.choices, default=OtpPurpose.LOGIN)
    code_hash = models.CharField(max_length=64)  # HMAC-SHA256 hex; the code itself is never stored
    failed_attempts = models.IntegerField(default=0)
    created_at = models.DateTimeField(db_index=True)
    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'OtpCodes'


class SmsPurpose(models.IntegerChoices):
    OTP = 1, 'Otp'
    RENEWAL_REMINDER = 2, 'RenewalReminder'
    RENEWAL_RESULT = 3, 'RenewalResult'


class SmsLog(models.Model):
    phone_number = models.CharField(max_length=20, db_index=True)
    purpose = models.IntegerField(choices=SmsPurpose.choices)
    text = models.TextField(null=True, blank=True)  # never set for OTP messages
    accepted = models.BooleanField(default=False)
    provider_status = models.CharField(max_length=50, null=True, blank=True)
    provider_message_id = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'SmsLogs'
