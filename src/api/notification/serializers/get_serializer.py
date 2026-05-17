from rest_framework import serializers

from src.api.users.serializers import UsersSerializer
from src.apps.notification.models import Notification


class ReadOnlyNotificationSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    user = UsersSerializer()

    class Meta:
        model = Notification
        fields = ["id", "user", "message", "is_read"]
