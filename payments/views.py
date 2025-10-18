from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
from django.conf import settings
import json
import stripe
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO


# MongoDB helper
from nexplumb.mongodb import get_mongo_collection, init_mongo

# Initialize Stripe and MongoDB
stripe.api_key = settings.STRIPE_SECRET_KEY
init_mongo()


def payments(request):
    """
    Render the payments page with all transactions.
    """
    collection = get_mongo_collection("transactions")

    # 🧹 Purana data front-end pe show nahi karwana, to empty list bhej do
    transactions = []

    return render(
        request,
        "payments/payments.html",
        {
            "transactions": transactions,
            "STRIPE_PUBLISHABLE_KEY": settings.STRIPE_PUBLISHABLE_KEY,
        },
    )


@csrf_exempt
def add_payment(request):
    """
    Add a payment using Stripe live processing.
    Save transaction to MongoDB after payment confirmation.
    """
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request"}, status=400)

    try:
        data = json.loads(request.body.decode("utf-8"))
        print("🔍 Incoming POST data:", data)  # Debug log
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    customer_name = data.get("customer", "").strip()
    service_name = data.get("service", "").strip()
    amount_str = str(data.get("amount", "0")).strip()

    # Temporary placeholder (frontend doesn’t send real card number)
    card_number = data.get("card_number", "4242424242424242").replace(" ", "")

    # Basic validation
    if not customer_name or not service_name or not amount_str:
        return JsonResponse({"success": False, "error": "Missing fields"}, status=400)

    try:
        amount_cents = int(float(amount_str) * 100)
    except ValueError:
        return JsonResponse({"success": False, "error": "Invalid amount"}, status=400)

    try:
        # Create a Stripe PaymentIntent
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency="usd",
            payment_method_types=["card"],
            metadata={
                "customer": customer_name,
                "service": service_name,
            },
        )
        print("✅ Stripe Intent Created:", intent.id)
    except stripe.error.StripeError as e:
        print("❌ Stripe error:", str(e))
        return JsonResponse(
            {"success": False, "error": f"Stripe error: {str(e)}"}, status=400
        )

    # Auto generate transaction ID safely
    collection = get_mongo_collection("transactions")
    last = collection.find_one(sort=[("transaction_id", -1)])
    if last and "transaction_id" in last:
        try:
            last_num = int(last["transaction_id"].split("-")[1])
        except Exception:
            last_num = 1000
    else:
        last_num = 1000

    transaction_id = f"#TXN-{last_num + 1}"
    date_today = datetime.now().strftime("%b %d, %Y")

    transaction = {
        "transaction_id": transaction_id,
        "customer": customer_name,
        "service": service_name,
        "date": date_today,
        "amount": amount_str,
        "status": "pending",
        "stripe_payment_intent": intent.id,
    }

    try:
        result = collection.insert_one(transaction)
        transaction["_id"] = str(result.inserted_id)
    except Exception as db_err:
        print("❌ MongoDB insert error:", db_err)
        return JsonResponse({"success": False, "error": "Database error"}, status=500)

    return JsonResponse(
        {
            "success": True,
            "transaction": transaction,
            "client_secret": intent.client_secret,
        }
    )


@csrf_exempt
def confirm_payment(request):
    """
    Update MongoDB transaction status after successful Stripe confirmation.
    """
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request"}, status=400)

    try:
        data = json.loads(request.body.decode("utf-8"))
        intent_id = data.get("payment_intent_id")
    except Exception as e:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    if not intent_id:
        return JsonResponse(
            {"success": False, "error": "Missing payment_intent_id"}, status=400
        )

    try:
        collection = get_mongo_collection("transactions")

        # Find the record using stripe_payment_intent
        transaction = collection.find_one({"stripe_payment_intent": intent_id})
        if not transaction:
            return JsonResponse(
                {"success": False, "error": "Transaction not found"}, status=404
            )

        # ✅ Update the status to "success"
        collection.update_one(
            {"_id": transaction["_id"]}, {"$set": {"status": "success"}}
        )
        transaction["status"] = "success"

        return JsonResponse({"success": True, "transaction": transaction})
    except Exception as e:
        print("❌ confirm_payment error:", e)
        return JsonResponse({"success": False, "error": str(e)}, status=500)


def download_invoice(request, invoice_id):
    """
    Generate a professional invoice PDF with header, footer, and company branding.
    """
    # Example static data (you can replace this with MongoDB fetch)
    invoice_data = {
        "invoice_id": invoice_id,
        "issued_date": "Aug 15, 2023",
        "due_date": "Aug 30, 2023",
        "customer": "John Smith",
        "status": "Paid",
        "amount": "$420",
        "company_name": "Nexplumb Solutions",
        "company_address": "123 Business Ave, New York, USA",
        "company_email": "support@nexplumb.com",
    }

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # ---------- Header ----------
    p.setFillColor(colors.HexColor("#1a73e8"))
    p.rect(0, height - 80, width, 80, fill=1)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 50, invoice_data["company_name"])
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 65, invoice_data["company_address"])
    p.drawString(50, height - 77, invoice_data["company_email"])

    # ---------- Invoice Title ----------
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(50, height - 120, f"INVOICE #{invoice_data['invoice_id']}")

    # ---------- Invoice Info ----------
    p.setFont("Helvetica", 12)
    p.drawString(50, height - 160, f"Issued Date: {invoice_data['issued_date']}")
    p.drawString(50, height - 180, f"Due Date: {invoice_data['due_date']}")
    p.drawString(50, height - 200, f"Customer: {invoice_data['customer']}")
    p.drawString(50, height - 220, f"Status: {invoice_data['status']}")
    p.drawString(50, height - 240, f"Amount: {invoice_data['amount']}")

    # ---------- Divider Line ----------
    p.setStrokeColor(colors.HexColor("#1a73e8"))
    p.setLineWidth(1.2)
    p.line(50, height - 260, width - 50, height - 260)

    # ---------- Payment Details ----------
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, height - 290, "Payment Summary:")
    p.setFont("Helvetica", 12)
    p.drawString(70, height - 310, "Service Description: Plumbing Installation")
    p.drawString(70, height - 330, f"Total Amount: {invoice_data['amount']}")
    p.drawString(70, height - 350, "Payment Method: Stripe")

    # ---------- Footer ----------
    p.setStrokeColor(colors.lightgrey)
    p.line(50, 80, width - 50, 80)
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    p.drawCentredString(width / 2, 65, "Thank you for your business!")
    p.drawCentredString(width / 2, 50, "© 2025 Nexplumb Solutions | www.nexplumb.com")

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="Invoice_{invoice_data["invoice_id"]}.pdf"'
    )
    return response
