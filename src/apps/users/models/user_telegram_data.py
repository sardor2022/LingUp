from django.db import models

from src.apps.common.models import BaseModel


class Laguage(models.TextChoices):
    ENGLISH = ("eng", "ENG")
    UZBEK = ("uz", "UZ")
    RUSSIAN = ("ru", "RU")


class UserTelegramData(BaseModel):
    tg_id = models.BigIntegerField(unique=True)
    language = models.CharField(max_length=3, choices=Laguage.choices)
    phone_number = models.CharField(max_length=14)
    name = models.CharField(max_length=200)

    class Meta:
        db_table = "user_telegram_data"
