from django.db import models
from django.core.validators import RegexValidator
from src.apps.common.models import BaseModel


class Contact(BaseModel):
    tg_id = models.BigIntegerField(default=1000)
    full_name = models.CharField(max_length=200)
    phone_number = models.CharField(
        max_length=13,
        validators=[
            RegexValidator(
                regex=r'^\+998\d{9}$',
                message="Telefon raqam +998 bilan boshlanishi va 9 ta raqamdan iborat bo‘lishi kerak."
            )
        ]
    )
    description = models.TextField(default="")

    class Meta:
        db_table = "contact"

    def __str__(self):
        return self.full_name
