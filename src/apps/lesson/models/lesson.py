from django.db import models

from src.apps.category.models import Category
from src.apps.common.models import BaseModel
from src.apps.users.models import Users


class Lesson(BaseModel):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.TextField()
    students = models.ManyToManyField(Users)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "lesson"

    def __str__(self):
        return self.name
