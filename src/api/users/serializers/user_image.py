from rest_framework import serializers

from src.apps.users.models import UserImage


class UserImageSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserImage
        fields = ["id", "image"]
