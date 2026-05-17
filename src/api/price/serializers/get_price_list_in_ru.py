from rest_framework import serializers

from src.apps.price.models import PriceList


class PriceListRuSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = PriceList
        fields = ["id", 'course_ru', "price",'order', "description_ru", "is_active"]