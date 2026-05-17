from rest_framework import serializers
from django.conf import settings
from src.api.lesson.serializers import LessonSerializer
from src.apps.theme.models import Theme


class ThemeSerializer(serializers.ModelSerializer):
    lesson = LessonSerializer(read_only=True)
    video = serializers.SerializerMethodField()
    thumbnail = serializers.SerializerMethodField()

    class Meta:
        model = Theme
        fields = ("id", "name", "description", "video", "thumbnail", "image", "lesson", "order")

    def get_video(self, obj):
        if not obj.bunny_video_id:
            return None

        hostname = settings.BUNNY_STREAM_HOSTNAME

        return f"https://{hostname}/{obj.bunny_video_id}/playlist.m3u8"

    def get_thumbnail(self, obj):
        if not obj.bunny_video_id:
            return None

        hostname = settings.BUNNY_STREAM_HOSTNAME
        return f"https://{hostname}/{obj.bunny_video_id}/thumbnail.jpg"