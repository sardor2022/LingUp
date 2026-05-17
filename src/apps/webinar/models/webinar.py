from django.db import models
from django.utils import timezone
from django_minio_backend import MinioBackend, iso_date_prefix

from src.apps.common.models import BaseModel


class Webinar(BaseModel):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(
        storage=MinioBackend(bucket_name="lingup"), upload_to=iso_date_prefix
    )
    date = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} - {self.date}"

    class Meta:
        db_table = "webinar"
