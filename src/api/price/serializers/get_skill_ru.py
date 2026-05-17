from rest_framework import serializers

from .get_price_list_in_ru import PriceListRuSerializer
from src.apps.price.models import Skill


class SkillRuSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    price_list = PriceListRuSerializer(read_only=True)

    class Meta:
        model = Skill
        fields = ["id", "name_ru", 'price_list', 'order', "status"]
