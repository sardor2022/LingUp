from rest_framework import serializers

from src.apps.category.models import CategoryRating


class CategoryRatingSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = CategoryRating
        fields = ["id", "rating", "category", "user", "description"]
