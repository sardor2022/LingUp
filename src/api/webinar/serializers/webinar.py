from rest_framework import serializers

from src.apps.webinar.models import Webinar


class WebinarSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Webinar
        fields = ["id", "title", "description", "image", "date", "is_active"]
