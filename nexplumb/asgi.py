# nexplumb/asgi.py
import os
import django
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator
import chat.routing  # 👈 WebSocket URLs yahan se import

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexplumb.settings')
django.setup()

# HTTP + WebSocket dono handle honge
application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AllowedHostsOriginValidator(   # ✅ security ke liye
        AuthMiddlewareStack(
            URLRouter(
                chat.routing.websocket_urlpatterns
            )
        )
    ),
})
