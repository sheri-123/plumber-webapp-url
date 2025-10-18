# bookings/views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from datetime import datetime
from .models import BookingManager


def bookings(request):
    """Render the main bookings page"""
    return render(request, 'bookings/bookings.html')


@csrf_exempt
@require_http_methods(["GET"])
def get_bookings(request):
    """API: Get all bookings"""
    try:
        result = BookingManager.get_all_bookings()
        if result.get("success"):
            return JsonResponse({"success": True, "bookings": result.get("bookings", [])})
        else:
            return JsonResponse({"success": False, "error": result.get("error", "Failed to fetch bookings")})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
def create_booking(request):
    """API: Create a new booking (user side, always status=pending)"""
    try:
        data = json.loads(request.body)

        # Validate required fields
        required_fields = [
            'service_type', 'customer_name', 'customer_phone', 
            'customer_email', 'address', 'booking_date', 'booking_time'
        ]
        for field in required_fields:
            if field not in data or not data[field]:
                return JsonResponse({'success': False, 'error': f'Missing required field: {field}'})

        booking_data = {
            'service_type': data['service_type'],
            'customer_name': data['customer_name'],
            'customer_phone': data['customer_phone'],
            'customer_email': data['customer_email'],
            'address': data['address'],
            'booking_date': data['booking_date'],
            'booking_time': data['booking_time'],
            'description': data.get('description', ''),
            'status': 'pending',  # always default
            'priority': data.get('priority', 'normal'),
            'emergency': data.get('emergency', False)
        }

        result = BookingManager.create_booking(booking_data)
        if result.get("success"):
            return JsonResponse({"success": True, "booking_id": result.get("id")})
        else:
            return JsonResponse({"success": False, "error": result.get("error", "Failed to create booking")})

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
def update_booking_status(request):
    """API: Update booking status (admin)"""
    try:
        data = json.loads(request.body)
        booking_id = data.get('booking_id')
        status = data.get('status')

        if not booking_id or not status:
            return JsonResponse({'success': False, 'error': 'Missing booking_id or status'})

        allowed_statuses = ['pending', 'confirmed', 'completed', 'cancelled']
        if status not in allowed_statuses:
            return JsonResponse({'success': False, 'error': f'Invalid status. Allowed: {allowed_statuses}'})

        result = BookingManager.update_booking_status(booking_id, status)
        return JsonResponse(result)

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})



@csrf_exempt
@require_http_methods(["GET"])
def get_calendar_data(request):
    """API: Get bookings for calendar view"""
    try:
        year = int(request.GET.get('year', datetime.now().year))
        month = int(request.GET.get('month', datetime.now().month))

        # Get all bookings and filter by month
        all_bookings_result = BookingManager.get_all_bookings()
        if not all_bookings_result.get("success"):
            return JsonResponse({'success': False, 'error': all_bookings_result.get("error")})

        bookings = all_bookings_result.get("bookings", [])
        month_bookings = []

        for booking in bookings:
            booking_date = booking.get('booking_date')
            if not booking_date:
                continue

            try:
                dt = datetime.strptime(booking_date, "%Y-%m-%d")
            except ValueError:
                continue  # Skip invalid date formats

            if dt.year == year and dt.month == month:
                month_bookings.append({
                    'date': booking_date,
                    'count': 1,
                    'service_type': booking.get('service_type', '')
                })

        return JsonResponse({'success': True, 'calendar_data': month_bookings})

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
