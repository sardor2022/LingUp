from rest_framework import serializers

from src.api.users.serializers import UsersSerializer
from src.apps.category.models import Category
from src.apps.lesson.models import Lesson


class LessonPostSerializer(serializers.ModelSerializer):
    students = UsersSerializer(read_only=True, many=True)
    category = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Category.objects.all()
    )

    class Meta:
        model = Lesson
        fields = ("name", "students", "description", "category")
