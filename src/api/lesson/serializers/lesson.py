from rest_framework import serializers

from src.api.category.serializers import CategorySerializer
from src.api.users.serializers import UsersSerializer
from src.apps.lesson.models import Lesson


class LessonSerializer(serializers.ModelSerializer):
    students = UsersSerializer(read_only=True, many=True)
    category = CategorySerializer()

    class Meta:
        model = Lesson
        fields = ("id", "name", "students", "description", "category", "order")
