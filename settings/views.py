# settings/views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# import from your mongodb.py
from nexplumb.mongodb import get_mongo_collection, init_mongo

# Initialize Mongo connection when this file loads
init_mongo()


def settings(request):
    """Render the main settings page."""
    return render(request, 'settings/settings.html')


@csrf_exempt
def update_settings(request):
    """Handle AJAX POST requests from frontend and save settings in MongoDB."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            section = data.get('section')  # e.g. 'profile', 'appearance', etc.
            payload = data.get('data')     # actual settings data

            if not section or not payload:
                return JsonResponse({"success": False, "error": "Invalid data format"}, status=400)

            # Get MongoDB collection (you can use one collection for all settings)
            collection = get_mongo_collection("user_settings")

            # For demo, assuming single user — in real app, use user_id from request.user.id
            user_id = "demo_user"

            # Update or insert settings for that section
            collection.update_one(
                {"user_id": user_id},
                {"$set": {f"{section}": payload}},
                upsert=True
            )

            return JsonResponse({
                "success": True,
                "message": f"{section.capitalize()} settings saved to MongoDB."
            })

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)




