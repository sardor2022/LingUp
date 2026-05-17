from rest_framework import serializers

from src.apps.price.models import PriceList



class PriceListSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = PriceList
        fields = ["id", 'course', "price", 'order', "description", "is_active"]
