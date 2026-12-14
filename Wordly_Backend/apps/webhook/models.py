from django.db import models

# Create your models here.

class WebHook(models.Model):
    message = models.CharField(max_length=255,null=True,blank=True)
    timeStamp = models.DateTimeField()
    subscriptionRequestId = models.CharField(max_length=255)
    paymentId = models.IntegerField(null=True,blank=True)
    paymentStatus = models.CharField(max_length=100,null=True,blank=True)
    subscriptionId = models.IntegerField()
    subscriptionStatus = models.CharField(max_length=100,null=True,blank=True)
    dueDate = models.DateField(null=True,blank=True)
    nextPaymentDate = models.DateField(null=True,blank=True)
    amount = models.FloatField(null=True,blank=True)
    trxId = models.CharField(max_length=50,null=True,blank=True)
    trxDate = models.DateTimeField(null=True,blank=True)
    reverseTrxId = models.CharField(max_length=50,null=True,blank=True)
    refundedAmount = models.FloatField(null=True, blank=True)
    reversTrxDate = models.DateTimeField(null=True, blank=True)
    firstPayment= models.BooleanField(null=True,blank=True)
    cancelledBy= models.CharField(max_length=50,null=True,blank=True)
    isVerified = models.BooleanField(default=False,null=True,blank=True)
    redditEventSent = models.BooleanField(default=False)
    snapEventSent = models.BooleanField(default=False)
    payer = models.CharField(max_length=20,null=True,blank=True)
    frequency = models.CharField(max_length=20,null=True,blank=True)
    merchantShortCode = models.CharField(max_length=20,null=True,blank=True)
    subscriptionReference = models.CharField(max_length=20,null=True,blank=True)
    message = models.TextField(null=True,blank=True)
    errorCode = models.CharField(max_length=50,null=True,blank=True)


class WebhookInbox(models.Model):
    """Durable receipt before a provider callback is routed to either backend."""

    event_key = models.CharField(max_length=64, unique=True)
    payload = models.JSONField()
    target = models.CharField(max_length=16, default='pending')
    processed_at = models.DateTimeField(null=True, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)
    attempts = models.PositiveIntegerField(default=0)
    last_error = models.TextField(blank=True, default='')

    class Meta:
        indexes = [models.Index(fields=['processed_at', 'attempts', 'id'], name='wh_inbox_retry_idx')]
