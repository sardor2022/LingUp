from rest_framework import serializers

from src.apps.lesson.models import Lesson
from src.apps.theme.models import Theme


class ThemePostSerializer(serializers.ModelSerializer):
    lesson = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Lesson.objects.all()
    )

    class Meta:
        model = Theme
        fields = ("id", "name", "description", "video", "image", "lesson")
