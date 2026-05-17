from rest_framework import serializers

from src.api.course.serializers import CourseSerializer
from src.api.users.serializers import UsersSerializer
from src.apps.category.models import Category


class CategorySerializer(serializers.ModelSerializer):
    students = UsersSerializer(read_only=True, many=True)
    course = CourseSerializer()

    class Meta:
        model = Category
        fields = ("name", "price", "students", "course")
