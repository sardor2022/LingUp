from rest_framework import serializers

from src.apps.notification.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "user", "message", "is_read"]
