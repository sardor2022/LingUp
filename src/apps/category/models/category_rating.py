from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from src.apps.common.models import BaseModel
from src.apps.users.models.user import Users

from .category import Category


class CategoryRating(BaseModel):
    rating = models.FloatField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    user = models.ForeignKey(Users, on_delete=models.CASCADE)

    class Meta:
        db_table = "category_rating"

    def __str__(self):
        return f"{self.category} - {self.rating}"
