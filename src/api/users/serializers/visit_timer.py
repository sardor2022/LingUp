from src.apps.users.models import VisitTimer
from rest_framework import serializers


class TimerSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    remaining_seconds = serializers.SerializerMethodField()
    remaining_hours = serializers.SerializerMethodField()

    class Meta:
        model = VisitTimer
        fields = [
            'id',
            "ip_address",
            "start_time",
            "duration_hours",
            "remaining_seconds",
            "remaining_hours"
        ]
        read_only_fields = ["ip_address", "start_time", "remaining_seconds", "remaining_hours"]

    def get_remaining_seconds(self, obj):
        from django.utils import timezone
        elapsed = timezone.now() - obj.start_time
        return max(obj.duration_hours * 3600 - int(elapsed.total_seconds()), 0)

    def get_remaining_hours(self, obj):
        return round(self.get_remaining_seconds(obj) / 3600, 2)
