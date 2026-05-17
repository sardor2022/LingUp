from rest_framework import serializers

from src.apps.category.models import Category
from src.apps.course.models import Course
from src.apps.users.models import Users


class CategoryPostSerializer(serializers.ModelSerializer):
    students = serializers.PrimaryKeyRelatedField(
        queryset=Users.objects.all(), many=True
    )
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())

    class Meta:
        model = Category
        fields = ("name", "price", "students", "course")
