from django.db import models
from django.contrib.auth.models import User, Group
from apps.cms.models import Company
# Create your models here.


USERS_STATUS = (
    ('active','Active'),
    ('inactive','Inactive')
)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    designation = models.CharField(max_length=200, null=True, blank=True)
    msisdn = models.IntegerField(null=True, blank=True)
    status = models.CharField(choices=USERS_STATUS, max_length=200, default='active')
    role = models.ForeignKey(Group, on_delete=models.SET_NULL, default=None, null=True, blank=True)
    # r_token = models.TextField(null=True,blank=True,default='')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"