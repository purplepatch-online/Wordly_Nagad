from django.contrib import admin
from .models import *
# Register your models here.
admin.site.register(Questions)

@admin.register(Rules)
class RulesAdmin(admin.ModelAdmin):
    list_display = ['id', 'company', 'category', 'user', 'leaderboardDuration','is_event', 'event_type', 'events', 'status', 'created_at', 'updated_at']
    search_fields = ['id', 'category', 'events']


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'name', 'msisdn','companyStatus', 'created_at', 'updated_at']
    search_fields = ['id', 'name', 'companyStatus']