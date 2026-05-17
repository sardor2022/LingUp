from django.db import models


class Role(models.TextChoices):
    USER = (
        "user",
        "Users",
    )
    ADMIN = "admin", "Admin"
