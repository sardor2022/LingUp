from django.db import models

from src.apps.common.models import BaseModel

from .user import Users


class UserSession(BaseModel):
    user = models.OneToOneField(Users, on_delete=models.CASCADE, related_name="session")
    token_jti = models.CharField(max_length=255)

    class Meta:
        db_table = "users_session"
