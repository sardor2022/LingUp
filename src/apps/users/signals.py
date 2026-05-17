from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from src.apps.notification.models import Notification
from src.apps.notification.utils import send_ws_notification


@receiver(user_logged_in)
def notify_user_on_login(sender, request, user, **kwargs):
    msg = f"Welcome back, {user.first_name or user.email}!"
    Notification.objects.create(user=user, message=msg)
    send_ws_notification(user.id, msg)
