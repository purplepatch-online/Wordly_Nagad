import datetime

from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum, Count
from django.db.models.functions import Cast
from django.db.models.signals import post_save
from django.db.models.signals import pre_save
from django.dispatch import receiver
from rest_framework.fields import DurationField
from apps.cms.models import *
from .utils import generated_ref_code
import uuid
from django.utils.timezone import now
from ..subscription.models import Subscriptions


class Participant(models.Model):
    class Meta:
        indexes = [models.Index(fields=['msisdn', 'event', 'time_taken'], name='qp_user_event_time_idx')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.CharField(max_length=15,default=None)
    category = models.CharField(max_length=200, null=True)
    question = models.ForeignKey(Questions, on_delete=models.CASCADE, related_name='participant')
    selected_answer = models.CharField(max_length=200)
    is_right = models.IntegerField(default=None)
    time_taken = models.DateTimeField(auto_now=True)
    round_number = models.IntegerField(default=None)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    useragent = models.TextField(null=True,blank=True)
    domain = models.CharField(max_length=500,null=True,blank=True)
    origin = models.CharField(max_length=500,null=True,blank=True)
    ondemand=models.IntegerField(default=0,null=True,blank=True)



    # def __str__(self):
    #     return f"{self.user.username} - {self.question.question}"


DIFFICULTY_LEVEL = (
    ('easy', 'easy'),
    ('medium', 'medium'),
    ('hard', 'hard'),
)


class MemoryMatchParticipant(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.CharField(max_length=15,default=None)
    total_time = models.IntegerField(default=0)
    round_number = models.IntegerField(default=None)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    useragent = models.TextField(null=True,blank=True)
    domain = models.CharField(max_length=500,null=True,blank=True)
    origin = models.CharField(max_length=500,null=True,blank=True)
    difficulty_level = models.CharField(max_length=10, choices=DIFFICULTY_LEVEL, default='easy')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)


    def __str__(self):
        return f"{self.msisdn} - {self.difficulty_level} - {self.total_time}"


class QuizPlaySummery(models.Model):
    class Meta:
        indexes = [models.Index(fields=['msisdn', 'date', 'event', 'portal'], name='qs_user_date_event_portal_idx')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.CharField(max_length=15, default=None)
    category = models.CharField(max_length=200, null=True)
    time_taken = models.IntegerField(default=0)
    round_number = models.IntegerField(default=None)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    right_count = models.IntegerField(default=0)
    question_count = models.IntegerField(default=0,null=True,blank=True)
    date = models.DateField(null=True, blank=True)
    sync=models.BooleanField(default=False,null=True,blank=True)
    round_questions = models.JSONField(default=list,null=True,blank=True)
    paymentStatus = models.CharField(max_length=30,default='N/A')
    payer = models.CharField(max_length=20,default='N/A')
    serviceType = models.CharField(max_length=20,default='N/A')
    amount = models.FloatField(null=True, blank=True)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    ondemand = models.IntegerField(default=0, null=True, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    is_valid = models.BooleanField(default=True)
    status = models.CharField(max_length=20, default="VALID")
    reason_msg = models.CharField(max_length=255, null=True, blank=True)

    sub_topic = models.CharField(max_length=200, null=True)


class QuizPlayRecords(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.CharField(max_length=15, default=None)
    category = models.CharField(max_length=200, null=True)
    time_taken = models.IntegerField(default=0)
    round_number = models.IntegerField(default=None)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    right_count = models.IntegerField(default=0)
    question_count = models.IntegerField(default=0,null=True,blank=True)
    date = models.DateField(null=True, blank=True)
    sync=models.BooleanField(default=False,null=True,blank=True)
    round_questions = models.JSONField(default=list,null=True,blank=True)
    paymentStatus = models.CharField(max_length=30,default='N/A')
    payer = models.CharField(max_length=20,default='N/A')
    serviceType = models.CharField(max_length=20,default='N/A')
    amount = models.FloatField(null=True, blank=True)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    ondemand = models.IntegerField(default=0, null=True, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    is_valid = models.BooleanField(default=True)
    status = models.CharField(max_length=20, default="VALID")
    reason_msg = models.CharField(max_length=255, null=True, blank=True)

    sub_topic = models.CharField(max_length=200, null=True)

#
# @receiver(post_save, sender=Participant)
# def create_profile(sender, instance, created, **kwargs):
#     this_day = datetime.datetime.now().strftime('%Y-%m-%d')
#     if created:
#         try:
#             print(instance.msisdn, created)
#             data = Participant.objects.filter(msisdn=instance.msisdn, time_taken__icontains=this_day,
#                                               event=instance.event, round_number=instance.round_number,
#                                               portal=instance.portal)
#             first_time = data.first().time_taken
#             difference = (instance.time_taken - first_time).total_seconds()
#             data = data.values('user', 'msisdn', 'round_number', 'event', 'portal').annotate(
#                 right_count=Sum('is_right'),question_count=Count('question'))
#             print('data', data[0].get('right_count'))
#             qps = QuizPlaySummery.objects.filter(date=this_day,
#                                                  msisdn=instance.msisdn,
#                                                  event=instance.event,
#                                                  portal=instance.portal,
#                                                  round_number=instance.round_number
#                                                  ).first()
#
#             if qps:
#                 qps.right_count = data[0].get('right_count')
#                 qps.question_count = data[0].get('question_count')
#                 qps.time_taken = difference
#                 qps.save()
#             else:
#                 serviceType = 'Tournament'
#                 if instance.event.id == 34:
#                     serviceType = 'Daily'
#
#                 sub = Subscriptions.objects.filter(serviceType=serviceType,company_id=instance.portal,user__username=instance.msisdn,status='SUCCEEDED',paymentStatus='SUCCEEDED_PAYMENT').first()
#                 paymentStatus = 'FAILED_PAYMENT'
#                 payer = 'N/A'
#                 amount = None
#                 if sub:
#                     paymentStatus= sub.paymentStatus
#                     payer = sub.payer
#                     amount = sub.amount
#                 QuizPlaySummery.objects.create(msisdn=instance.msisdn, date=this_day, event=instance.event,
#                                                round_number=instance.round_number,
#                                                right_count=data[0].get('right_count'),
#                                                question_count=data[0].get('question_count'),
#                                                time_taken=difference,
#                                                paymentStatus=paymentStatus,
#                                                payer= payer,
#                                                portal= instance.portal,
#                                                serviceType = serviceType,
#                                                amount = amount)
#         except:
#             pass

#
# @receiver(post_save, sender=Participant)
# def create_profile(sender, instance, created, **kwargs):
#     this_day = datetime.datetime.now().strftime('%Y-%m-%d')
#     if created:
#         try:
#             print(instance.msisdn, created)
#
#             # Filter participants for the same msisdn, event, and round_number on the same day
#             data = Participant.objects.filter(
#                 msisdn=instance.msisdn,
#                 event=instance.event,
#                 round_number=instance.round_number,
#                 time_taken__date=this_day
#             )
#
#             # Calculate right_count and total_time_taken in seconds
#             aggregated_data = data.values('round_number').annotate(
#                 right_count=Sum('is_right'),
#                 total_time_taken=Sum(Cast('time_taken', DurationField()))  # Convert to seconds
#             ).first()  # Get the first result, which contains the aggregated data
#
#             if aggregated_data:
#                 right_count = aggregated_data.get('right_count', 0)
#                 total_time_taken = aggregated_data.get('total_time_taken', 0)
#
#                 qps = QuizPlaySummery.objects.filter(
#                     date=this_day,
#                     msisdn=instance.msisdn,
#                     event=instance.event,
#                     round_number=instance.round_number
#                 ).first()
#
#                 if qps:
#                     # Update existing summary
#                     qps.right_count = right_count
#                     qps.question_count = data.count()  # Count of questions attempted
#                     qps.time_taken = total_time_taken.total_seconds()  # Convert duration to total seconds
#                     qps.save()
#                 else:
#                     # Create new summary entry
#                     QuizPlaySummery.objects.create(
#                         msisdn=instance.msisdn,
#                         date=this_day,
#                         event=instance.event,
#                         round_number=instance.round_number,
#                         right_count=right_count,
#                         question_count=data.count(),  # Count of questions attempted
#                         time_taken=total_time_taken.total_seconds()  # Convert duration to total seconds
#                     )
#         except Exception as e:
#             print(f"Error processing participant data: {e}")

class ParticipantDetail(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True)
    name = models.CharField(max_length=200, null=True)
    avatar_id = models.IntegerField(null=True, blank=True)
    avatar_img = models.ImageField(upload_to='images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    code = models.CharField(max_length=12, null=True, blank=True)
    redeemed_code = models.CharField(max_length=12, null=True, blank=True)
    r_token = models.TextField(null=True, blank=True, default='')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, related_name='+')
    point = models.IntegerField(null=True, blank=True, default=0)
    otp = models.CharField(max_length=6, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    promo = models.CharField(max_length=50,null=True,blank=True)

    class Meta:
        unique_together = ('user', 'company')


# @receiver(post_save, sender=User)
# def create_profile(sender, instance, created, **kwargs):
#     if created:
#         ParticipantDetail.objects.create(user=instance)


@receiver(pre_save, sender=ParticipantDetail)
def generate_reference_code(sender, instance, **kwargs):
    if not instance.code:
        instance.code = str(uuid.uuid4())[:12]



class RedeemDetails(models.Model):
    referral_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    referee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    redeemed_code = models.CharField(max_length=12, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    point = models.IntegerField(null=True, blank=True, default=0)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)

    @property
    def redemption_count(self):
        return RedeemDetails.objects.filter(referee=self.referral_user).count()

    def get_participant_info(self):
        return {
            'referral_user_username': self.referral_user.username if self.referral_user else None,
            'referee_username': self.referee.username if self.referee else None,
            'created_at': self.created_at,
            'points': self.point,
        }


@receiver(post_save, sender=ParticipantDetail)
def create_redeem_details(sender, instance, created, **kwargs):
    if instance.redeemed_code:
        # Create a RedeemDetails instance to record the redemption
        if not RedeemDetails.objects.filter(referral_user=instance.user, redeemed_code=instance.redeemed_code, portal_id=instance.company_id):
            referer = ParticipantDetail.objects.filter(code=instance.redeemed_code).first()
            if referer:
                RedeemDetails.objects.create(referral_user=instance.user, redeemed_code=instance.redeemed_code, referee=referer.user, portal_id=instance.company_id)




class PromoCode(models.Model):
    promo_code = models.CharField(max_length=6, unique=True, editable=False)
    validity = models.DateTimeField()
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def is_valid(self):
        return self.validity > now()

    def __str__(self):
        return self.promo_code

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Promo Code'
        verbose_name_plural = 'Promo Codes'



class SpecialPromoCode(models.Model):
    name = models.CharField(max_length=255)
    avatar = models.URLField()
    promo_code = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)



class TempQuizPlaySummery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    msisdn = models.CharField(max_length=15, default=None)
    category = models.CharField(max_length=200, null=True)
    time_taken = models.IntegerField(default=0)
    round_number = models.IntegerField(default=None)
    event = models.ForeignKey(Rules, on_delete=models.CASCADE, null=True)
    right_count = models.IntegerField(default=0)
    question_count = models.IntegerField(default=0,null=True,blank=True)
    date = models.DateField(null=True, blank=True)
    sync=models.BooleanField(default=False,null=True,blank=True)
    round_questions = models.JSONField(default=list,null=True,blank=True)
    paymentStatus = models.CharField(max_length=30,default='N/A')
    payer = models.CharField(max_length=20,default='N/A')
    serviceType = models.CharField(max_length=20,default='N/A')
    amount = models.FloatField(null=True, blank=True)
    portal = models.ForeignKey(Company, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

class WeeklyWinnerHistoryTemp(models.Model):
    msisdn = models.CharField(max_length=15)
    payer = models.CharField(max_length=20,null=True,blank=True)
    event_id = models.IntegerField(default=0)
    service_type = models.CharField(max_length=50,null=True,blank=True)
    category = models.CharField(max_length=50, null=True, blank=True)
    right_count = models.IntegerField(default=0)
    time_taken = models.IntegerField(default=0)
    serial_no = models.IntegerField(default=0)
    user_id = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    status = models.IntegerField(default=1)
    week_start_date = models.DateField(null=True, blank=True)
    week_end_date = models.DateField(null=True, blank=True)
    portal_id = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.msisdn} - {self.serial_no}"

class DailyWinnerHistoryTemp(models.Model):
    msisdn = models.CharField(max_length=15)
    payer = models.CharField(max_length=20, null=True, blank=True)
    event_id = models.IntegerField(default=0)
    service_type = models.CharField(max_length=50, null=True, blank=True)
    category = models.CharField(max_length=50, null=True, blank=True)
    right_count = models.IntegerField(default=0)
    time_taken = models.IntegerField(default=0)
    serial_no = models.IntegerField(default=0)
    user_id = models.BigIntegerField(default=0)
    subscription_id = models.BigIntegerField(default=0)
    webhook_id = models.BigIntegerField(default=0)
    date = models.DateField(null=True, blank=True)
    status = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    portal_id = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.msisdn} - {self.serial_no}"



class UserMigrationAudit(models.Model):
    old_user = models.ForeignKey(
        User, related_name="migration_old_user",
        on_delete=models.SET_NULL, null=True
    )
    new_user = models.ForeignKey(
        User, related_name="migration_new_user",
        on_delete=models.SET_NULL, null=True
    )

    old_msisdn = models.CharField(max_length=20)
    new_msisdn = models.CharField(max_length=20)

    profile_name = models.CharField(max_length=255, blank=True, null=True)
    previous_profile_name = models.CharField(max_length=255, blank=True, null=True)

    service_type = models.CharField(max_length=100)


    previous_subscription_user = models.CharField(max_length=20)
    current_subscription_user = models.CharField(max_length=20)

    payment_exists = models.BooleanField(default=False)

    subscription = models.ForeignKey(
        Subscriptions,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    action = models.CharField(
        max_length=20,
        choices=[
            ("RENAMED", "Renamed"),
            ("UPDATED", "Updated"),
            ("SKIPPED", "Skipped"),
            ("TOKEN_MOVED", "Token Moved"),
            ("TOKEN_CREATED", "Token Created"),
        ],
    )

    remarks = models.TextField(blank=True)

    created_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="migration_created_by"
    )

    created_at = models.DateTimeField(auto_now_add=True)

#
# @receiver(post_save, sender=Participant)
# def create_profile(sender, instance, created, **kwargs):
#     this_day = datetime.datetime.now().strftime('%Y-%m-%d')
#     if created:
#         try:
#             print(instance.msisdn, created)
#             data = Participant.objects.filter(msisdn=instance.msisdn, time_taken__icontains=this_day,
#                                               event=instance.event, round_number=instance.round_number,
#                                               portal=instance.portal)
#             first_time = data.first().time_taken
#             difference = (instance.time_taken - first_time).total_seconds()
#             data = data.values('user', 'msisdn', 'round_number', 'event', 'portal').annotate(
#                 right_count=Sum('is_right'),question_count=Count('question'))
#             print('data', data[0].get('right_count'))
#             qps = TempQuizPlaySummery.objects.filter(date=this_day,
#                                                  msisdn=instance.msisdn,
#                                                  event=instance.event,
#                                                  portal=instance.portal,
#                                                  round_number=instance.round_number
#                                                  ).first()
#
#             if qps:
#                 qps.right_count = data[0].get('right_count')
#                 qps.question_count = data[0].get('question_count')
#                 qps.time_taken = difference
#                 qps.save()
#             else:
#                 serviceType = 'Tournament'
#                 if instance.event.id == 34:
#                     serviceType = 'Daily'
#
#                 sub = Subscriptions.objects.filter(serviceType=serviceType,company_id=instance.portal,user__username=instance.msisdn,status='SUCCEEDED',paymentStatus='SUCCEEDED_PAYMENT').first()
#                 paymentStatus = 'FAILED_PAYMENT'
#                 payer = 'N/A'
#                 amount = None
#                 if sub:
#                     paymentStatus= sub.paymentStatus
#                     payer = sub.payer
#                     amount = sub.amount
#                 TempQuizPlaySummery.objects.create(msisdn=instance.msisdn, date=this_day, event=instance.event,
#                                                round_number=instance.round_number,
#                                                right_count=data[0].get('right_count'),
#                                                question_count=data[0].get('question_count'),
#                                                time_taken=difference,
#                                                paymentStatus=paymentStatus,
#                                                payer= payer,
#                                                portal= instance.portal,
#                                                serviceType = serviceType,
#                                                amount = amount)
#         except:
#             pass
