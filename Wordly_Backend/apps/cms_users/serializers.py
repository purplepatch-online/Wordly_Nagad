from django.contrib.auth.models import User
from rest_framework import serializers

class UsersSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        exclude = ('is_staff', 'is_superuser', 'is_active', 'groups', 'user_permissions', 'last_login')
