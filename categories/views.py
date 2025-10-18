from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.conf import settings
import stripe
from .models import CustomerOrder  # MongoEngine Document
import json
import stripe
from decimal import Decimal, InvalidOperation

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


# ------------------- CATEGORIES PAGE -------------------
def categories(request):
    """Render categories page with demo data"""
    demo_categories = [
        {
            'name': 'Residential Plumbing',
            'description': 'Complete plumbing solutions for homes, apartments, and residential properties.',
            'image': 'https://images.unsplash.com/photo-1584622650111-993a426fbf0a?...',
            'badge': 'Popular',
            'projects_count': 156,
            'satisfaction_rate': 98,
            'response_time': '24h'
        },
        {
            'name': 'Commercial Plumbing',
            'description': 'Professional plumbing services for offices, restaurants, and commercial buildings.',
            'image': 'https://images.unsplash.com/photo-1600585154340-be6161a56a0c?...',
            'badge': 'Business',
            'projects_count': 87,
            'satisfaction_rate': 96,
            'response_time': '48h'
        },
        {
            'name': 'Emergency Services',
            'description': '24/7 emergency plumbing services for urgent repairs and critical situations.',
            'image': 'https://images.unsplash.com/photo-1621905252507-b35492cc74b4?...',
            'badge': '24/7',
            'projects_count': 64,
            'satisfaction_rate': 100,
            'response_time': '1h'
        }
    ]

    demo_services = [
        {'name': 'Drain Cleaning', 'icon': '🚰', 'jobs_completed': 156, 'avg_price': '$285', 'rating': 4.9},
        {'name': 'Toilet Repair', 'icon': '🚽', 'jobs_completed': 142, 'avg_price': '$220', 'rating': 4.8},
        {'name': 'Leak Detection', 'icon': '💧', 'jobs_completed': 128, 'avg_price': '$340', 'rating': 4.9},
        {'name': 'Water Heater Repair', 'icon': '🔥', 'jobs_completed': 115, 'avg_price': '$420', 'rating': 4.7},
        {'name': 'Fixture Installation', 'icon': '🚿', 'jobs_completed': 98, 'avg_price': '$580', 'rating': 4.8},
    ]

    demo_packages = [
        {
            'name': 'Basic Maintenance',
            'price': 299,  # ✅ int not string
            'duration': 'One-time service',
            'is_popular': False,
            'features': [
                'Complete system inspection',
                'Drain cleaning for up to 2 drains',
                'Fixture check-up',
                'Water pressure test',
                'Basic leak detection',
                '30-day warranty'
            ]
        },
        {
            'name': 'Premium Care',
            'price': 599,  # ✅ int
            'duration': 'One-time service',
            'is_popular': True,
            'features': [
                'Everything in Basic Maintenance',
                'Water heater inspection',
                'Pipe insulation',
                'Advanced leak detection',
                'Priority scheduling',
                '1 year warranty'
            ]
        },
        {
            'name': 'Annual Plan',
            'price': 999,  # ✅ int
            'duration': 'Yearly subscription',
            'is_popular': False,
            'features': [
                'Everything in Premium Care',
                '4 scheduled visits',
                'Emergency service discount (20%)',
                'Parts discount (15%)',
                'Free minor repairs',
                '2 year warranty'
            ]
        }
    ]

    context = {
        'categories': demo_categories,
        'services': demo_services,
        'packages': demo_packages,
        'STRIPE_PUBLISHABLE_KEY': settings.STRIPE_PUBLISHABLE_KEY
    }
    return render(request, 'categories/categories.html', context)


# ------------------- PAYMENT PROCESS -------------------
@csrf_exempt
@require_http_methods(["POST"])
def process_payment(request):
    try:
        data = json.loads(request.body or '{}')

        name = data.get("name") or data.get("customer_name") or data.get("fullName") or "Guest"
        email = data.get("email") or data.get("customer_email")
        phone = data.get("phone") or data.get("customer_phone") or ""
        package_name = data.get("planName") or data.get("package_name") or data.get("packageName") or "Package"
        amount_str = data.get("amount") or data.get("total_amount") or "0"

        # ✅ Normalize amount safely
        try:
            cleaned_amount = str(amount_str).replace("$", "").replace(",", "").strip()
            amount_decimal = Decimal(cleaned_amount)
            amount_cents = int(amount_decimal * 100)
        except (InvalidOperation, ValueError):
            return JsonResponse({"success": False, "error": "Invalid amount format"}, status=400)

        if not email:
            return JsonResponse({"success": False, "error": "Missing required field: email"}, status=400)

        # ✅ Create PaymentIntent
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency="usd",
            metadata={
                "package_name": package_name,
                "customer_name": name,
                "customer_email": email
            },
            receipt_email=email
        )

        # ✅ Save to MongoDB
        order = CustomerOrder(
            customer_name=name,
            customer_email=email,
            customer_phone=phone,
            package_name=package_name,
            total_amount=float(amount_decimal),  # ✅ store as float for Mongo
            order_date=timezone.now(),
            payment_status="pending",
            payment_id=intent.id
        )
        order.save()

        return JsonResponse({
            "success": True,
            "client_secret": intent.client_secret,
            "order_id": str(order.id)
        })

    except stripe.error.CardError as e:
        return JsonResponse({"success": False, "error": f"Card error: {str(e)}"}, status=400)
    except stripe.error.StripeError as e:
        return JsonResponse({"success": False, "error": f"Stripe error: {str(e)}"}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": f"Server error: {str(e)}"}, status=500)


# ------------------- SERVICES APIs -------------------
def get_category_services(request, category_name):
    services_data = {
        'residential': [
            {'name': 'Residential Drain Cleaning', 'description': 'Complete drain cleaning', 'price': 150, 'icon': '🚰'},
            {'name': 'Toilet Repair & Installation', 'description': 'Fix leaks, clogs, toilets', 'price': 120, 'icon': '🚽'},
        ],
        'commercial': [
            {'name': 'Commercial Drain Cleaning', 'description': 'Industrial drain cleaning', 'price': 300, 'icon': '🚰'},
            {'name': 'Grease Trap Services', 'description': 'Maintenance of grease traps', 'price': 500, 'icon': '🛢️'},
        ],
        'emergency': [
            {'name': 'Burst Pipe Repair', 'description': 'Emergency burst pipe fix', 'price': 200, 'icon': '🚨'},
            {'name': 'Sewer Backup Emergency', 'description': 'Immediate sewer backup response', 'price': 300, 'icon': '⚠️'},
        ],
    }
    services = services_data.get(category_name.lower(), [])
    return JsonResponse({"category": category_name, "services": services})


def get_service_packages(request):
    packages_data = [
        {'name': 'Basic Maintenance', 'price': 299, 'duration': 'One-time service', 'is_popular': False},
        {'name': 'Premium Care', 'price': 599, 'duration': 'One-time service', 'is_popular': True},
        {'name': 'Annual Plan', 'price': 999, 'duration': 'Yearly subscription', 'is_popular': False},
    ]
    return JsonResponse({"packages": packages_data})
