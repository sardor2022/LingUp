from rest_framework import serializers

from src.apps.users.models import Users


class UsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ["id", "first_name", "last_name", "email", "is_staff"]
