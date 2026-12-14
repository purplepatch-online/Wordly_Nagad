from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.campaign.models import Campaign
from apps.cms.models import Company


# Create your models here.

SERVICE_TYPE = (
    ('Daily','Daily'),
    ('Tournament','Tournament'),
    ('Wordly','Wordly'),
)

class Subscriptions(models.Model):
    user = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, null=True, blank=True)
    serviceType = models.CharField(choices=SERVICE_TYPE,max_length=50,default='Daily',null=True,blank=True)
    click_id = models.CharField(max_length=100,null=True,blank=True)
    source = models.CharField(max_length=200,null=True,blank=True)
    SubscriptionID = models.IntegerField(null=True, blank=True)
    createdAt = models.DateTimeField(null=True, blank=True)
    modifiedAt = models.DateTimeField(null=True, blank=True)
    subscriptionRequestId = models.CharField(max_length=100)
    requesterId = models.IntegerField(null=True, blank=True)
    serviceId = models.IntegerField(null=True, blank=True)
    paymentType = models.CharField(max_length=20,null=True,blank=True)
    subscriptionType = models.CharField(max_length=20,null=True,blank=True)
    amountQueryUrl = models.CharField(max_length=100,null=True,blank=True)
    amount = models.FloatField(null=True,blank=True)
    firstPaymentAmount = models.CharField(max_length=100,null=True,blank=True)
    maxCapRequired = models.BooleanField(null=True,blank=True)
    maxCapAmount = models.CharField(max_length=100,null=True,blank=True)
    frequency = models.CharField(max_length=20,null=True,blank=True)
    startDate = models.DateField(null=True,blank=True)
    expiryDate = models.DateField(null=True,blank=True)
    merchantId = models.IntegerField(null=True,blank=True)
    payerType = models.CharField(max_length=20,null=True,blank=True)
    payer = models.CharField(max_length=20,null=True,blank=True)
    currency = models.CharField(max_length=10,null=True,blank=True)
    nextPaymentDate = models.DateField(null=True,blank=True)
    status = models.CharField(max_length=20,null=True,blank=True)
    subscriptionReference = models.CharField(max_length=20,null=True,blank=True)
    extraParams = models.JSONField(default=dict, null=True,blank=True)
    cancelledBy = models.CharField(max_length=100,null=True,blank=True)
    cancelledTime = models.DateTimeField(null=True,blank=True)
    enabled = models.BooleanField(default=False,null=True,blank=True)
    active = models.BooleanField(default=False,null=True,blank=True)
    expired = models.BooleanField(default=False,null=True,blank=True)
    rrule = models.CharField(max_length=100,null=True,blank=True)
    verified = models.BooleanField(default=False,null=True,blank=True)
    isPassback = models.BooleanField(default=False,null=True,blank=True)
    firstPaymentVerify = models.BooleanField(default=False,null=True,blank=True)
    paymentId = models.IntegerField(null=True,blank=True)
    paymentStatus = models.CharField(max_length=100,null=True,blank=True,default='FAILED_PAYMENT')
    last_payment = models.DateField(null=True,blank=True)
    next_payment = models.DateField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    request_data = models.JSONField(default=dict,null=True,blank=True)



@receiver(post_save, sender=Subscriptions)
def update_subscription_createdAt(sender, instance, **kwargs):
    # Subtract 6 hours from the WebHook's timestamp
    adjusted_timestamp = instance.created_at - timedelta(hours=6)

    print('adjusted_timestamp',adjusted_timestamp)

    # Find the related subscription by subscriptionRequestId
    post_save.disconnect(update_subscription_createdAt, sender=Subscriptions)
    instance.createdAt=adjusted_timestamp
    instance.save()
    post_save.connect(update_subscription_createdAt, sender=Subscriptions)



class WordlySubscriptions(models.Model):
    user = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, null=True, blank=True)
    serviceType = models.CharField(choices=SERVICE_TYPE,max_length=50,default='Daily',null=True,blank=True)
    click_id = models.CharField(max_length=100,null=True,blank=True)
    source = models.CharField(max_length=200,null=True,blank=True)
    SubscriptionID = models.IntegerField(null=True, blank=True)
    createdAt = models.DateTimeField(null=True, blank=True)
    modifiedAt = models.DateTimeField(null=True, blank=True)
    subscriptionRequestId = models.CharField(max_length=100)
    requesterId = models.IntegerField(null=True, blank=True)
    serviceId = models.IntegerField(null=True, blank=True)
    paymentType = models.CharField(max_length=20,null=True,blank=True)
    subscriptionType = models.CharField(max_length=20,null=True,blank=True)
    amountQueryUrl = models.CharField(max_length=100,null=True,blank=True)
    amount = models.FloatField(null=True,blank=True)
    firstPaymentAmount = models.CharField(max_length=100,null=True,blank=True)
    maxCapRequired = models.BooleanField(null=True,blank=True)
    maxCapAmount = models.CharField(max_length=100,null=True,blank=True)
    frequency = models.CharField(max_length=20,null=True,blank=True)
    startDate = models.DateField(null=True,blank=True)
    expiryDate = models.DateField(null=True,blank=True)
    merchantId = models.IntegerField(null=True,blank=True)
    payerType = models.CharField(max_length=20,null=True,blank=True)
    payer = models.CharField(max_length=20,null=True,blank=True)
    currency = models.CharField(max_length=10,null=True,blank=True)
    nextPaymentDate = models.DateField(null=True,blank=True)
    status = models.CharField(max_length=20,null=True,blank=True)
    subscriptionReference = models.CharField(max_length=20,null=True,blank=True)
    extraParams = models.JSONField(default=dict, null=True,blank=True)
    cancelledBy = models.CharField(max_length=100,null=True,blank=True)
    cancelledTime = models.DateTimeField(null=True,blank=True)
    enabled = models.BooleanField(default=False,null=True,blank=True)
    active = models.BooleanField(default=False,null=True,blank=True)
    expired = models.BooleanField(default=False,null=True,blank=True)
    rrule = models.CharField(max_length=100,null=True,blank=True)
    verified = models.BooleanField(default=False,null=True,blank=True)
    isPassback = models.BooleanField(default=False,null=True,blank=True)
    firstPaymentVerify = models.BooleanField(default=False,null=True,blank=True)
    paymentId = models.IntegerField(null=True,blank=True)
    paymentStatus = models.CharField(max_length=100,null=True,blank=True,default='SUCCEEDED_PAYMENT')
    last_payment = models.DateField(null=True,blank=True)
    next_payment = models.DateField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
