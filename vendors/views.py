from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import smtplib, ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from bson import ObjectId

from nexplumb.mongodb import get_mongo_collection


# Vendor page
def vendors(request):
    return render(request, "vendors/vendors.html")


# Place order API
@csrf_exempt
def place_order(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # ✅ Save order in MongoDB
            orders = get_mongo_collection("orders")
            result = orders.insert_one(data)

            # ✅ Send email confirmation
            sender_email = "muhammadshaheryar1920@gmail.com"
            receiver_email = data["email"]
            password = "vikw kwmp vcav igas"  # Gmail App Password

            message = MIMEMultipart("alternative")
            message["Subject"] = "Order Confirmation"
            message["From"] = sender_email
            message["To"] = receiver_email

            html = f"""
            <html>
            <body>
                <h2>Thank you for your order, {data['name']}!</h2>
                <p>Your order with <b>{data['vendor']}</b> has been placed successfully.</p>
                <p>Our team will contact you soon within 24 hours.</p>
                <br>
                <p><b>Order Details:</b></p>
                <ul>
                    <li>Product: {data['product']}</li>
                    <li>Quantity: {data['quantity']}</li>
                    <li>Address: {data['address']}</li>
                </ul>
                <p>Regards,<br>Plumbing Dashboard Team</p>
            </body>
            </html>
            """
            message.attach(MIMEText(html, "html"))

            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, password)
                server.sendmail(sender_email, receiver_email, message.as_string())

            return JsonResponse({"success": True, "id": str(result.inserted_id)})

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False, "error": "Invalid request method"})


# ✅ Add vendor API
@csrf_exempt
def add_vendor(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # ✅ Save vendor in MongoDB
            vendors = get_mongo_collection("vendors")
            result = vendors.insert_one(data)

            return JsonResponse({
                "success": True,
                "message": "Vendor added successfully!",
                "id": str(result.inserted_id)
            })

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False, "error": "Invalid request method"})
