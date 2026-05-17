from datetime import timedelta

from django.db import models
from django.utils import timezone

from .user import Users


def time_default():
    return timezone.now() + timedelta(minutes=10)


class Code(models.Model):
    user = models.ForeignKey(Users, on_delete=models.PROTECT)
    code = models.CharField(max_length=6, unique=True)
    expired_time = models.DateTimeField(default=time_default)

    def save(self, *args, **kwargs):
        if not self.expired_time:
            self.expired_time = timezone.now() + timedelta(minutes=5)
        super().save(*args, **kwargs)

    class Meta:
        db_table = "code"
