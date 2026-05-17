from django.db import models

from src.apps.common.models import BaseModel


class VisitTimer(BaseModel):
    ip_address = models.GenericIPAddressField(unique=True)
    start_time = models.DateTimeField()
    duration_hours = models.PositiveIntegerField(default=24)

    def __str__(self):
        return self.ip_address

    class Meta:
        db_table = 'visit_timer'
