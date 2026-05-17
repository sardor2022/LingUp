from django.db import models
from django_minio_backend import MinioBackend, iso_date_prefix

from src.apps.common.models import BaseModel


class UserImage(BaseModel):
    image = models.ImageField(
        storage=MinioBackend(bucket_name="lingup"), upload_to=iso_date_prefix
    )

    class Meta:
        db_table = "user_image"
