from django.db import models

from src.apps.common.models import BaseModel


class Course(BaseModel):
    name = models.CharField(max_length=200)

    class Meta:
        db_table = "course"

    def __str__(self):
        return self.name
