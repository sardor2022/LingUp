from rest_framework import serializers

from src.apps.price.models import Skill
from .get_price_list_in_uz import PriceListUzSerializer


class SkillUzSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    price_list = PriceListUzSerializer(read_only=True)

    class Meta:
        model = Skill
        fields = ["id", "name_uz", 'price_list', 'order', "status"]
