from django.db.models.signals import post_save
from django.dispatch import receiver

from src.apps.lesson.models import Lesson
from src.apps.notification.models import Notification
from src.apps.notification.utils import send_ws_notification
from src.apps.users.models import Users


@receiver(post_save, sender=Lesson)
def notify_users_on_new_course(sender, instance, created, **kwargs):
    if created:
        for user in Users.objects.all():
            msg = f"New lesson '{instance.name}' has been added!"
            Notification.objects.create(user=user, message=msg)
            send_ws_notification(user.id, msg)
