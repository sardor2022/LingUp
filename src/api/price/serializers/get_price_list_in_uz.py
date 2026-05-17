from rest_framework import serializers

from src.apps.price.models import PriceList



class PriceListUzSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = PriceList
        fields = ["id", 'course_uz', "price", 'order', "description_uz", "is_active"]