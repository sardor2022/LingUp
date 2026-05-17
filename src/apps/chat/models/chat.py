import uuid

from django.db import models

from src.apps.common.models import BaseModel
from src.apps.users.models import Users


class Chat(BaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="user_chats")
    admin = models.ForeignKey(
        Users, on_delete=models.CASCADE, related_name="admin_chats"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat between {self.user} and {self.admin}"
