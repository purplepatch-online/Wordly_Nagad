from rest_framework import serializers

from apps.campaign.models import Adnetwork, Campaign

class AdnetworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Adnetwork
        fields = "__all__"

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = "__all__"

    def get_fields(self):
        fields = super().get_fields()
        # CampaignViewSet currently has no write permissions. Keep the new
        # callback (which can contain network account identifiers) out of it;
        # configure it through the protected CampaignForm instead.
        fields.pop("passback_url", None)
        return fields


