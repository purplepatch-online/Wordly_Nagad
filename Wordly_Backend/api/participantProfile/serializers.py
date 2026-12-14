import datetime

from django.db.models import Max
from rest_framework import serializers

from api.constants import DOMAIN, SERVICE_TYPES
from apps.report.models import TenTkWinner, DailySummary
from apps.subscription.wordly_status import get_sub_history, get_subscription_status_list
from helpers.helper import get_profile_leaderboard, get_profile_winner, get_profile_winner_wordly
from apps.quizapp.models import *

SUBSCRIBE_URL = f'{DOMAIN}/wordly/subscription/create/'
WORDLY_EVENTS = [67, 79]


class WordlySubscriptionFields:
    """isSubscribe, isSubscribeWordly, ... for every Wordly game, read once per player from the Nagad ledger."""

    def _subscribed(self, obj, service):
        if obj.promo:
            return True
        cache = self.__dict__.setdefault('_subscribed_cache', {})
        if obj.user_id not in cache:
            cache[obj.user_id] = get_subscription_status_list(obj.user)
        return cache[obj.user_id].get(service.lower(), False)


def _add_subscription_fields(cls, services):
    for service in services:
        field = 'isSubscribe' if service == 'Daily' else f'isSubscribe{service}'
        cls._declared_fields[field] = serializers.SerializerMethodField(read_only=True)
        setattr(cls, f'get_{field}', (lambda svc: lambda self, obj: self._subscribed(obj, svc))(service))
    return cls


class ParticipantProfileSerializer(WordlySubscriptionFields, serializers.ModelSerializer):
    leaderboard = serializers.SerializerMethodField(read_only=True)
    winner = serializers.SerializerMethodField(read_only=True)
    msisdn = serializers.CharField(source='user.username', allow_null=True, read_only=True)
    subURL = serializers.SerializerMethodField(read_only=True)
    redemption_count = serializers.SerializerMethodField(read_only=True)
    payment_history = serializers.SerializerMethodField(read_only=True)
    event_history = serializers.SerializerMethodField(read_only=True)
    isTenTkWinner = serializers.SerializerMethodField(read_only=True)
    isDailyWinner = serializers.SerializerMethodField(read_only=True)
    round_play = serializers.SerializerMethodField(read_only=True)
    winner_wordly = serializers.SerializerMethodField(read_only=True)

    def get_isTenTkWinner(self, obj):
        return TenTkWinner.objects.filter(msisdn=obj.user.username, pushFlag=False).exists()

    def get_isDailyWinner(self, obj):
        return DailySummary.objects.filter(msisdn=obj.user.username, pushFlag=False).exists()

    def get_payment_history(self, obj):
        return get_sub_history(obj.user)

    def get_redemption_count(self, obj):
        return RedeemDetails.objects.filter(referee=obj.user).count()

    def get_subURL(self, obj):
        return SUBSCRIBE_URL

    def get_leaderboard(self, obj):
        return get_profile_leaderboard(obj.user.username, self.context.get('portal'))

    def get_winner(self, obj):
        return get_profile_winner(obj.user.username)

    def get_winner_wordly(self, obj):
        return get_profile_winner_wordly(obj.user.username)

    def get_event_history(self, obj):
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        return list(QuizPlaySummery.objects.filter(msisdn=obj.user.username, date=today)
                    .values('event_id').annotate(Max('round_number')))

    def get_round_play(self, obj):
        return round_play(obj, self.context.get('portal'))

    class Meta:
        model = ParticipantDetail
        fields = '__all__'


class ParticipantProfileSerializerOnly(WordlySubscriptionFields, serializers.ModelSerializer):
    msisdn = serializers.CharField(source='user.username', allow_null=True, read_only=True)

    class Meta:
        model = ParticipantDetail
        fields = '__all__'


class PlayerProfileSerializer(WordlySubscriptionFields, serializers.ModelSerializer):
    id = serializers.IntegerField(source='user.id', allow_null=True, read_only=True)
    msisdn = serializers.CharField(source='user.username', allow_null=True, read_only=True)
    round_play = serializers.SerializerMethodField(read_only=True)

    def get_round_play(self, obj):
        return round_play(obj, self.context.get('portal'))

    class Meta:
        model = ParticipantDetail
        fields = ['id', 'name', 'avatar_id', 'avatar_img', 'redeemed_code', 'msisdn', 'isSubscribeTournament',
                  'isSubscribe', 'round_play']


def round_play(obj, portal):
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    data = (QuizPlaySummery.objects.filter(msisdn=obj.user.username, date=today, event_id__in=WORDLY_EVENTS)
            .values('event_id').annotate(Max('round_number')))
    return {'portal': portal, 'round': sum(c.get('round_number__max') or 0 for c in data)}


_add_subscription_fields(ParticipantProfileSerializer, SERVICE_TYPES)
_add_subscription_fields(ParticipantProfileSerializerOnly, SERVICE_TYPES)
_add_subscription_fields(PlayerProfileSerializer, ['Daily', 'Tournament'])


class ParticipantEventSerializer(serializers.ModelSerializer):
    event_history = serializers.SerializerMethodField(read_only=True)

    def get_event_history(self, obj):
        print(obj.user.username)
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        data = QuizPlaySummery.objects.filter(msisdn=obj.user.username, date=today).values('event_id').annotate(
            Max('round_number'))
        return data

    class Meta:
        model = ParticipantDetail
        fields = ['event_history']


class QuizPlaySummerySerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizPlaySummery
        fields = '__all__'


class QuizPlayRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizPlayRecords
        fields = '__all__'
