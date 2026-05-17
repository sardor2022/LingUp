from django.contrib.auth.models import AbstractUser
from django.db import models

from .manager import CustomUserManager
from .role import Role


class Users(AbstractUser):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=200, blank=True, null=True)
    role = models.CharField(max_length=200, choices=Role.choices, default=Role.USER)
    is_active = models.BooleanField(default=True)

    REQUIRED_FIELDS = []
    USERNAME_FIELD = "email"

    objects = CustomUserManager()

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.email
