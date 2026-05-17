from rest_framework import serializers

from .price_list import PriceListSerializer
from src.apps.price.models import Skill


class SkillSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    price_list = PriceListSerializer(read_only=True)

    class Meta:
        model = Skill
        fields = ["id", "name", "status", 'order', 'price_list']
