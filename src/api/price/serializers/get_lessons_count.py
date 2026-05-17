from rest_framework import serializers


class LessonCountSerializer(serializers.Serializer):
    lesson_count = serializers.IntegerField(read_only=True)
    users_count = serializers.IntegerField(read_only=True)
