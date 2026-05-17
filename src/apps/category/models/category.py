from django.db import models

from src.apps.common.models import BaseModel
from src.apps.course.models import Course
from src.apps.users.models import Users


class Category(BaseModel):
    name = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    price = models.DecimalField(decimal_places=3, max_digits=10)
    students = models.ManyToManyField(Users)

    class Meta:
        db_table = "category"

    def __str__(self):
        return self.name
