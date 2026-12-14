from django.contrib import admin

from .models import NagadPayment, NagadSubscription, NagadToken, SmsLog


@admin.register(NagadSubscription)
class NagadSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'msisdn', 'service_type', 'status', 'weekly_fee', 'paid_until', 'next_charge_at', 'created_at')
    list_filter = ('status', 'service_type')
    search_fields = ('msisdn', 'subscription_request_id', 'nagad_customer_id')


@admin.register(NagadPayment)
class NagadPaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'kind', 'order_id', 'amount', 'status', 'status_code', 'created_at')
    list_filter = ('kind', 'status')
    search_fields = ('order_id', 'payment_reference_id', 'nagad_txn_id')


@admin.register(NagadToken)
class NagadTokenAdmin(admin.ModelAdmin):
    list_display = ('id', 'nagad_customer_id', 'masked_account_no', 'expires_at', 'created_at', 'revoked_at')
    exclude = ('protected_token',)


@admin.register(SmsLog)
class SmsLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'phone_number', 'purpose', 'accepted', 'provider_status', 'created_at')
    list_filter = ('purpose', 'accepted')
