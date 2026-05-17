from django.db import models
from django_minio_backend import MinioBackend, iso_date_prefix
from src.apps.common.models import BaseModel
from src.apps.lesson.models import Lesson


class Theme(BaseModel):
    name = models.CharField(max_length=255)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    description = models.TextField()
    bunny_video_id = models.CharField(max_length=100, blank=True)
    image = models.ImageField(
        storage=MinioBackend(bucket_name="lingup"),
        upload_to=iso_date_prefix
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "theme"

    def __str__(self):
        return self.name