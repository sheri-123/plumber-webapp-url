# chat/views.py
import os
import json
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
from django.utils import timezone
from bson import ObjectId
from nexplumb.mongodb import get_mongo_collection
from django.db.models import Q
from django.views.decorators.http import require_GET



def chat(request):
    """
    Render main chat UI.
    Optionally pass current user info or default room from backend.
    """
    return render(request, 'chat/chat.html', {})


@csrf_exempt
def upload_file(request):
    """
    Handle file upload in chat.
    - Saves file to MEDIA_ROOT/chat_files/
    - Stores metadata + message reference in MongoDB
    """
    if request.method != "POST":
        return JsonResponse({"error": "method not allowed"}, status=405)

    file = request.FILES.get("file")
    sender_id = request.POST.get("sender_id")
    sender_name = request.POST.get("sender_name")
    room = request.POST.get("room")

    if not file:
        return JsonResponse({"error": "no file provided"}, status=400)

    # optional: file validation
    MAX_SIZE_MB = 10
    if file.size > MAX_SIZE_MB * 1024 * 1024:
        return JsonResponse({"error": f"File too large (>{MAX_SIZE_MB}MB)"}, status=400)

    allowed_ext = [".jpg", ".jpeg", ".png", ".pdf", ".docx", ".txt", ".mp4"]
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in allowed_ext:
        return JsonResponse({"error": f"File type {ext} not allowed"}, status=400)

    # save file
    folder = os.path.join(settings.MEDIA_ROOT, "chat_files")
    os.makedirs(folder, exist_ok=True)
    filename = f"{timezone.now().strftime('%Y%m%d%H%M%S')}_{file.name}"
    filepath = os.path.join(folder, filename)

    with open(filepath, "wb+") as dest:
        for chunk in file.chunks():
            dest.write(chunk)

    # save metadata in mongo
    messages = get_mongo_collection("chat_messages")
    doc = {
        "room": room,
        "sender_id": sender_id,
        "sender_name": sender_name,
        "content": f"/media/chat_files/{filename}",
        "type": "file",
        "metadata": {"original_name": file.name, "size": file.size},
        "created_at": timezone.now(),
    }
    result = messages.insert_one(doc)

    return JsonResponse({
        "success": True,
        "file_url": doc["content"],
        "_id": str(result.inserted_id)
    })


def messages_api(request, room):
    """
    REST API: Return last N messages for a given chat room
    GET /chat/messages/<room>/?limit=50
    """
    try:
        limit = int(request.GET.get("limit", 100))
    except Exception:
        limit = 100

    coll = get_mongo_collection("chat_messages")
    cursor = coll.find({"room": room}).sort("created_at", -1).limit(limit)

    items = []
    for doc in cursor:
        items.append({
            "_id": str(doc.get("_id")),
            "room": doc.get("room"),
            "sender_id": doc.get("sender_id"),
            "sender_name": doc.get("sender_name"),
            "content": doc.get("content"),
            "type": doc.get("type"),
            "metadata": doc.get("metadata", {}),
            "created_at": (
                doc.get("created_at").isoformat() if doc.get("created_at") else None
            ),
        })

    items.reverse()  # return oldest first
    return JsonResponse({"messages": items})

@require_GET
def contacts_api(request):
    """
    REST API: Return list of chat contacts with last message.
    GET /chat/contacts/
    """
    coll = get_mongo_collection("chat_messages")

    # Get distinct room names
    rooms = coll.distinct("room")

    contacts = []
    for room in rooms:
        last_msg = coll.find({"room": room}).sort("created_at", -1).limit(1)
        last_msg = list(last_msg)
        if not last_msg:
            continue

        msg = last_msg[0]
        contacts.append({
            "room": room,
            "last_message": msg.get("content"),
            "sender_name": msg.get("sender_name"),
            "created_at": (
                msg.get("created_at").isoformat() if msg.get("created_at") else None
            ),
        })

    # Sort by last message time (descending)
    contacts.sort(key=lambda x: x["created_at"] or "", reverse=True)

    return JsonResponse({"contacts": contacts})