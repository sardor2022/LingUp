from rest_framework import serializers

from src.api.users.serializers import UsersSerializer
from src.apps.category.models import CategoryRating

from .category import CategorySerializer


class CategoryRatingGetSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    user = UsersSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = CategoryRating
        fields = ["id", "user", "category", "description"]
