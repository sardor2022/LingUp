from django.db import models

from src.apps.common.models import BaseModel
from .price import PriceList


class Skill(BaseModel):
    name = models.CharField(max_length=200)
    name_uz = models.CharField(max_length=200)
    name_ru = models.CharField(max_length=200)
    status = models.BooleanField(default=True)
    price_list = models.ForeignKey(PriceList, on_delete=models.PROTECT)
    order = models.IntegerField()

    class Meta:
        db_table = "skill"

    def __str__(self):
        return self.name
