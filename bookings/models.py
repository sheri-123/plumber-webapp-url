from datetime import datetime
from nexplumb.mongodb import get_mongo_collection
from bson import ObjectId

class BookingManager:
    COLLECTION_NAME = "bookings"

    @staticmethod
    def create_booking(booking_data):
        """Insert a new booking into MongoDB"""
        try:
            collection = get_mongo_collection(BookingManager.COLLECTION_NAME)
            now = datetime.utcnow()
            booking_data['created_at'] = now
            booking_data['updated_at'] = now
            booking_data['status'] = 'pending'  # default status
            result = collection.insert_one(booking_data)
            return {"success": True, "id": str(result.inserted_id)}
        except Exception as e:
            print(f"Error creating booking: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_all_bookings():
        """Return all bookings as a list of dicts"""
        try:
            collection = get_mongo_collection(BookingManager.COLLECTION_NAME)
            bookings = list(collection.find().sort('created_at', -1))

            for booking in bookings:
                booking['_id'] = str(booking['_id'])
                # Convert datetime to ISO string for frontend
                if isinstance(booking.get('created_at'), datetime):
                    booking['created_at'] = booking['created_at'].isoformat()
                if isinstance(booking.get('updated_at'), datetime):
                    booking['updated_at'] = booking['updated_at'].isoformat()
            return {"success": True, "bookings": bookings}
        except Exception as e:
            print(f"Error fetching bookings: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def update_booking_status(booking_id, status):
        """Update the status of a booking by its ID"""
        try:
            allowed_statuses = ['pending', 'confirmed', 'completed', 'cancelled']
            if status not in allowed_statuses:
                return {"success": False, "error": f"Invalid status. Allowed: {allowed_statuses}"}

            collection = get_mongo_collection(BookingManager.COLLECTION_NAME)
            result = collection.update_one(
                {'_id': ObjectId(booking_id)},
                {'$set': {'status': status, 'updated_at': datetime.utcnow()}}
            )

            if result.modified_count > 0:
                return {"success": True, "message": f"Booking status updated to {status}"}
            else:
                return {"success": False, "error": "Booking not found or status unchanged"}
        except Exception as e:
            print(f"Error updating booking status: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_bookings_for_month(year, month):
        """Return bookings for a specific month (for calendar view)"""
        try:
            all_result = BookingManager.get_all_bookings()
            if not all_result.get("success"):
                return {"success": False, "error": all_result.get("error")}

            bookings = all_result.get("bookings", [])
            month_bookings = []
            for b in bookings:
                booking_date = b.get('booking_date')
                if not booking_date:
                    continue
                try:
                    dt = datetime.strptime(booking_date, "%Y-%m-%d")
                except ValueError:
                    continue
                if dt.year == year and dt.month == month:
                    month_bookings.append({
                        'date': booking_date,
                        'count': 1,
                        'service_type': b.get('service_type', '')
                    })

            return {"success": True, "calendar_data": month_bookings}
        except Exception as e:
            print(f"Error fetching monthly bookings: {e}")
            return {"success": False, "error": str(e)}
