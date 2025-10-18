# chat/routing.py
from django.urls import re_path
from . import consumers

# -------------------- WebSocket Routing -------------------- #
# Har ek chat room ke liye unique WebSocket URL
# Example: ws://localhost:8000/ws/chat/room123/
websocket_urlpatterns = [
    re_path(
        r"^ws/chat/(?P<room_name>[\w\.\-]+)/$",
        consumers.ChatConsumer.as_asgi(),
        name="chat_socket"
    ),
]
