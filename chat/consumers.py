# chat/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from django.utils import timezone
from nexplumb.mongodb import get_mongo_collection

# -------------------- MongoDB Helpers -------------------- #
def mongo_insert_message(doc):
    """Insert chat message into MongoDB"""
    coll = get_mongo_collection("chat_messages")
    res = coll.insert_one(doc)
    return str(res.inserted_id)

def mongo_get_past_messages(room, limit=100):
    """Fetch past messages from MongoDB (latest first)"""
    coll = get_mongo_collection("chat_messages")
    cursor = coll.find({"room": room}).sort("created_at", -1).limit(limit)
    return list(cursor)

# -------------------- Chat Consumer -------------------- #
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """On WebSocket connect"""
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.group_name = f"chat_{self.room_name}"

        # Join group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Send recent messages (last 50) to the newly connected client
        past = await sync_to_async(mongo_get_past_messages)(self.room_name, 50)
        for m in reversed(past):  # oldest first
            m["_id"] = str(m.get("_id"))
            m["created_at"] = (
                m.get("created_at").isoformat() if m.get("created_at") else None
            )
            await self.send(
                text_data=json.dumps({"type": "past_message", "message": m})
            )

    async def disconnect(self, close_code):
        """On WebSocket disconnect"""
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        """Handle messages received from WebSocket"""
        if not text_data:
            return
        data = json.loads(text_data)
        action = data.get("action")

        # -------------------- Send Text / File / Emoji -------------------- #
        if action == "send_message":
            sender_id = data.get("sender_id")
            sender_name = data.get("sender_name")
            content = data.get("content")  # can be text, emoji, or file link
            msg_type = data.get("msg_type", "text")  # "text", "file", "emoji"
            metadata = data.get("metadata", {})

            doc = {
                "room": self.room_name,
                "sender_id": sender_id,
                "sender_name": sender_name,
                "content": content,
                "type": msg_type,
                "metadata": metadata or {},
                "created_at": timezone.now(),
            }

            inserted_id = await sync_to_async(mongo_insert_message)(doc)

            payload = {
                "type": "chat_message",
                "message": {
                    "_id": inserted_id,
                    "room": self.room_name,
                    "sender_id": sender_id,
                    "sender_name": sender_name,
                    "content": content,
                    "type": msg_type,
                    "metadata": metadata or {},
                    "created_at": timezone.now().isoformat(),
                },
            }
            await self.channel_layer.group_send(self.group_name, payload)

        # -------------------- WebRTC Signalling -------------------- #
        elif action in ("webrtc_offer", "webrtc_answer", "webrtc_ice"):
            payload = {
                "type": "signal_message",
                "signal": {
                    "action": action,
                    "from": data.get("from"),
                    "to": data.get("to"),
                    "data": data.get("data"),
                },
            }
            await self.channel_layer.group_send(self.group_name, payload)

        # -------------------- Share Location -------------------- #
        elif action == "share_location":
            sender_id = data.get("sender_id")
            sender_name = data.get("sender_name")
            coords = data.get("coords", {})

            doc = {
                "room": self.room_name,
                "sender_id": sender_id,
                "sender_name": sender_name,
                "content": "",
                "type": "location",
                "metadata": {"coords": coords},
                "created_at": timezone.now(),
            }

            inserted_id = await sync_to_async(mongo_insert_message)(doc)

            payload = {
                "type": "chat_message",
                "message": {
                    "_id": inserted_id,
                    "room": self.room_name,
                    "sender_id": sender_id,
                    "sender_name": sender_name,
                    "content": "",
                    "type": "location",
                    "metadata": {"coords": coords},
                    "created_at": timezone.now().isoformat(),
                },
            }
            await self.channel_layer.group_send(self.group_name, payload)

    # -------------------- Event Handlers -------------------- #
    async def chat_message(self, event):
        """Send chat message event to WebSocket"""
        await self.send(
            text_data=json.dumps({"type": "chat_message", "message": event["message"]})
        )

    async def signal_message(self, event):
        """Send WebRTC signalling event to WebSocket"""
        await self.send(
            text_data=json.dumps({"type": "signal", "signal": event["signal"]})
        )
