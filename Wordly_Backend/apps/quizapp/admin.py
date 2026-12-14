from django.contrib import admin
from .models import *

# Register your models here.

admin.site.register(ParticipantDetail)
admin.site.register(SpecialPromoCode)

@admin.register(MemoryMatchParticipant)
class MemoryMatchParticipantAdmin(admin.ModelAdmin):
    list_display = [
        "pk", "user", "msisdn", "difficulty_level", "total_time", "round_number", "event", "portal"   
    ]