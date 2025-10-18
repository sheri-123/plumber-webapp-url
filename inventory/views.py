from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from nexplumb.mongodb import get_mongo_collection
import json, smtplib, ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def inventory(request):
    return render(request, 'inventory/inventory.html')


# ---------------- ADD INVENTORY ----------------
@csrf_exempt
def add_inventory(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            collection = get_mongo_collection('inventory')
            item = {
                "name": data.get("name"),
                "category": data.get("category"),
                "sku": data.get("sku"),
                "stock": int(data.get("stock", 0)),
                "price": float(data.get("price", 0)),
                "supplier": data.get("supplier"),
                "description": data.get("description"),
                "minStock": int(data.get("minStock", 0)),
                "location": data.get("location"),
                "date_added": data.get("date_added"),
                "status": "In Stock" if int(data.get("stock", 0)) > 0 else "Out of Stock"
            }
            collection.insert_one(item)
            return JsonResponse({"success": True, "message": "Item added successfully!"})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)
    return JsonResponse({"success": False, "error": "Invalid request method"}, status=400)


# ---------------- GET INVENTORY (NEW) ----------------
@csrf_exempt
def get_inventory(request):
    """
    ✅ Fetch all inventory items from MongoDB
    Used to reload table data after page refresh.
    """
    if request.method == "GET":
        try:
            collection = get_mongo_collection('inventory')
            items = list(collection.find({}, {"_id": 0}))  # Hide _id for clean JSON
            return JsonResponse({"success": True, "items": items})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)
    return JsonResponse({"success": False, "error": "Invalid request method"}, status=400)


# ---------------- UPDATE INVENTORY ----------------
@csrf_exempt
def update_inventory(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            collection = get_mongo_collection('inventory')
            sku = data.get("sku")
            if not sku:
                return JsonResponse({"success": False, "error": "SKU is required to update"}, status=400)

            updated_item = {
                "name": data.get("name"),
                "category": data.get("category"),
                "stock": int(data.get("stock", 0)),
                "price": float(data.get("price", 0)),
                "supplier": data.get("supplier"),
                "description": data.get("description"),
                "minStock": int(data.get("minStock", 0)),
                "location": data.get("location"),
                "status": "In Stock" if int(data.get("stock", 0)) > 0 else "Out of Stock"
            }

            result = collection.update_one({"sku": sku}, {"$set": updated_item})
            if result.matched_count:
                return JsonResponse({"success": True, "message": "Item updated successfully"})
            else:
                return JsonResponse({"success": False, "error": "Item not found"}, status=404)

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)
    return JsonResponse({"success": False, "error": "Invalid request method"}, status=400)


# ---------------- DELETE INVENTORY ----------------
@csrf_exempt
def delete_inventory(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            sku = data.get("sku")
            if not sku:
                return JsonResponse({"success": False, "error": "SKU is required to delete"}, status=400)
            
            collection = get_mongo_collection('inventory')
            result = collection.delete_one({"sku": sku})
            if result.deleted_count:
                return JsonResponse({"success": True, "message": "Item deleted successfully"})
            else:
                return JsonResponse({"success": False, "error": "Item not found"}, status=404)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)
    return JsonResponse({"success": False, "error": "Invalid request method"}, status=400)


# ---------------- PLACE ORDER + EMAIL ----------------
@csrf_exempt
def place_order(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))

            # ✅ Required field validation
            required_fields = ["name", "email", "vendor", "product", "quantity", "address"]
            for field in required_fields:
                if not data.get(field):
                    return JsonResponse({"success": False, "error": f"Missing field: {field}"}, status=400)

            # ✅ Save order to MongoDB
            orders = get_mongo_collection("orders")
            result = orders.insert_one(data)

            # ✅ Email Configuration
            sender_email = "muhammadshaheryar1920@gmail.com"
            receiver_email = data["email"]
            app_password = "vikw kwmp vcav igas"  # Gmail App Password (use your own)
            
            # ✅ Email Template (Professional Look)
            message = MIMEMultipart("alternative")
            message["Subject"] = "✅ Order Confirmation - Plumbing Dashboard"
            message["From"] = sender_email
            message["To"] = receiver_email

            html = f"""
            <html>
            <body style="font-family: Arial, sans-serif; background-color: #f7f8fa; padding: 20px;">
                <div style="max-width: 600px; margin: auto; background: white; padding: 25px; border-radius: 8px;">
                    <h2 style="color: #0D6EFD;">Thank you for your order, {data['name']}!</h2>
                    <p>Your order with <b>{data['vendor']}</b> has been successfully placed.</p>

                    <h3 style="margin-top: 20px;">Order Details:</h3>
                    <ul style="line-height: 1.7;">
                        <li><b>Product:</b> {data['product']}</li>
                        <li><b>Quantity:</b> {data['quantity']}</li>
                        <li><b>Delivery Address:</b> {data['address']}</li>
                    </ul>

                    <p style="margin-top: 15px;">Our team will contact you soon within 24 hours.  
                    Your order will be delivered within <b>3-4 business days</b>.</p>

                    <p style="color: #555;">Warm regards,<br>
                    <b>Plumbing Dashboard Team</b></p>
                </div>
            </body>
            </html>
            """

            message.attach(MIMEText(html, "html"))

            # ✅ Send Email
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, app_password)
                server.sendmail(sender_email, receiver_email, message.as_string())

            return JsonResponse({
                "success": True,
                "message": "Order placed and confirmation email sent!",
                "id": str(result.inserted_id)
            })

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "Invalid request method"}, status=400)
