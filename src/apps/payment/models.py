from django.db import models
from django_minio_backend import MinioBackend, iso_date_prefix


class Payment(models.Model):
    card_number = models.CharField(max_length=16)
    full_name = models.CharField(max_length=128)
    type = models.CharField(max_length=16)

    class Meta:
        db_table = 'payment'
        verbose_name_plural = 'Payments'

class IsConfirmed(models.Model):
    full_name = models.CharField(max_length=128)
    phone = models.CharField(max_length=128)
    telegram_username = models.CharField(max_length=128)
    check_image = models.ImageField(
        storage=MinioBackend(bucket_name="lingup"),
        upload_to=iso_date_prefix
    )
    checked = models.BooleanField(default=False)

    class Meta:
        db_table = 'is_confirmed'
        verbose_name_plural = 'Is Confirmed'