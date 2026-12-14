from django.db import models

from apps.cms.models import Company

CAMPAIGN_STATUS = (
    ('active', 'Active'),
    ('inactive', 'Inactive')
)

PORTAL_LIST = (
    (15, 'Quizard'),
    (18, 'Wordly'),
    (21, 'Shadhin Music'),
    (22, 'Arcade'),
    (25, 'GP Arcade'),
)


# Create your models here.
class Adnetwork(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True, unique=True)
    description = models.CharField(max_length=200, default=None)
    passback_url = models.URLField(null=True, blank=True)
    click_id_name = models.CharField(max_length=50, default='click_id')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def __str__(self):
        return self.name


class Campaign(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True, unique=True)
    service = models.IntegerField(choices=PORTAL_LIST, null=True, blank=True,default=15)
    vendor = models.ForeignKey(Adnetwork, on_delete=models.CASCADE, default=None, null=True, blank=True)
    campaign_type = models.CharField(max_length=200, default=None)
    status = models.CharField(choices=CAMPAIGN_STATUS, max_length=200, default='inactive')
    payout = models.FloatField(max_length=200, null=True, blank=True)
    payoutBDT = models.FloatField(max_length=200, null=True, blank=True)
    url = models.CharField(max_length=200, null=True, blank=True)
    # Campaign-level override for networks that share an Adnetwork record but
    # require different conversion callback URLs per external campaign.
    passback_url = models.URLField(null=True, blank=True)
    conversion_count = models.IntegerField(default=0, null=True, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.payout is not None:
            self.payoutBDT = self.payout * 120
        super(Campaign, self).save(*args, **kwargs)

    def __str__(self):
        return self.name
