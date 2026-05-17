from django.db import models

# from src.apps.category.models import Category
from src.apps.common.models import BaseModel



class PriceList(BaseModel):
    # category = models.ForeignKey(Category, on_delete=models.PROTECT)
    course = models.CharField(max_length=200)
    course_uz = models.CharField(max_length=200)
    course_ru = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    description_uz = models.TextField()
    description_ru = models.TextField()
    is_active = models.BooleanField(default=False)
    order = models.IntegerField()

    class Meta:
        db_table = "price_list"

    def __str__(self):
        return f"{self.course} - {self.price}"
