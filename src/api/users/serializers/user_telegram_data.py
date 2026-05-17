from rest_framework import serializers

from src.apps.users.models.user_telegram_data import UserTelegramData


class UserTelegramDataSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserTelegramData
        fields = ["id", "tg_id", "name", "phone_number", "language"]
