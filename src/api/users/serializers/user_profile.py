from src.apps.users.models import Users
from rest_framework import serializers


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = (
            'id',
            'email',
            'first_name',
            'last_name',
            'role',
            'is_active',
        )