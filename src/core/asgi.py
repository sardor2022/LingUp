import os
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.core.settings")

django.setup()

import src.api.chat.routing as chat_routing
import src.api.notification.routing as notification_routing
from src.apps.common.middleware import JWTAuthMiddleware

application = ProtocolTypeRouter(
    {
        "http": get_asgi_application(),
        "websocket": JWTAuthMiddleware(
            URLRouter(
                notification_routing.websocket_urlpatterns
                + chat_routing.websocket_urlpatterns
            )
        ),
    }
)
