from rest_framework import serializers

from src.apps.course.models import Course


class CourseGetSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ("id", "name")
