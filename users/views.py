from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from bson import ObjectId
from django.contrib.auth import logout
from datetime import datetime, timedelta  # Fixed: Added timedelta import
from .forms import CustomSignupForm
from nexplumb.mongodb import get_mongo_collection  # ✅ central helper function


# ----------------- Normal Views ----------------- #

def users(request):
    """Users page render karega"""
    return render(request, "users/users.html")


def signup_view(request):
    """Signup form handle karega"""
    if request.method == "POST":
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ You have signed up successfully!")
            return redirect("users:signup")
        else:
            messages.error(request, "❌ Signup failed. Please correct the errors below.")
    else:
        form = CustomSignupForm()
    return render(request, "registration/signup.html", {"form": form})


class CustomLoginView(LoginView):
    """Custom login with messages"""
    template_name = "registration/login.html"
    success_url = reverse_lazy("dashboard:dashboard")

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated and "next" in request.GET:
            messages.warning(request, "⚠️ Please login first to access the dashboard.")
        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "✅ Login successful! Redirecting to dashboard...")
        super().form_valid(form)
        return redirect(f"{self.request.path}?login_success=true")

    def form_invalid(self, form):
        messages.error(self.request, "❌ Invalid username or password. Please try again.")
        return super().form_invalid(form)


# ----------------- API Views for MongoDB ----------------- #

@require_http_methods(["GET"])
def get_users(request):
    """Fetch all users from MongoDB with search and filter support"""
    try:
        users_col = get_mongo_collection("users")
        
        # Get query parameters
        search_query = request.GET.get('search', '').strip()
        role_filter = request.GET.get('role', '').strip()
        status_filter = request.GET.get('status', '').strip()
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 10))
        skip = (page - 1) * limit
        
        # Build MongoDB query
        mongo_query = {}
        
        # Search functionality - search in name, email, and phone
        if search_query:
            mongo_query['$or'] = [
                {'name': {'$regex': search_query, '$options': 'i'}},
                {'email': {'$regex': search_query, '$options': 'i'}},
                {'phone': {'$regex': search_query, '$options': 'i'}}
            ]
        
        # Role filter (ignore empty or 'all')
        if role_filter and role_filter.lower() != 'all':
            mongo_query['role'] = role_filter
        
        # Status filter (ignore empty or 'all')
        if status_filter and status_filter.lower() != 'all':
            mongo_query['status'] = status_filter
        
        # Get total count for pagination
        total_users = users_col.count_documents(mongo_query)
        
        # Fetch users with pagination
        users_cursor = users_col.find(mongo_query).sort("created_at", -1).skip(skip).limit(limit)
        users = list(users_cursor)
        
        # Convert ObjectId to string and format dates
        for u in users:
            u["id"] = str(u["_id"])  # Use 'id' instead of '_id' for frontend
            del u["_id"]  # Remove the original _id field
            
            # Format dates if they exist
            if "created_at" in u and isinstance(u["created_at"], datetime):
                u["created_at"] = u["created_at"].strftime('%Y-%m-%d %H:%M:%S')
            if "joined" in u and isinstance(u["joined"], datetime):
                u["joined"] = u["joined"].strftime('%b %d, %Y')
        
        # Calculate pagination info
        total_pages = (total_users + limit - 1) // limit  # Ceiling division
        
        response_data = {
            "success": True, 
            "users": users,
            "pagination": {
                "current_page": page,
                "total_pages": total_pages,
                "total_users": total_users,
                "has_previous": page > 1,
                "has_next": page < total_pages,
                "limit": limit
            },
            "filters": {
                "search_query": search_query,
                "role_filter": role_filter,
                "status_filter": status_filter
            }
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        return JsonResponse({"success": False, "error": str(e)}, status=500)



@require_http_methods(["GET"])
def get_users_autocomplete(request):
    """API for autocomplete search suggestions"""
    try:
        search_query = request.GET.get('q', '').strip()
        if not search_query:
            return JsonResponse({"success": True, "suggestions": []})
        
        users_col = get_mongo_collection("users")
        
        # Search in name, email, and phone for autocomplete
        mongo_query = {
            '$or': [
                {'name': {'$regex': search_query, '$options': 'i'}},
                {'email': {'$regex': search_query, '$options': 'i'}},
                {'phone': {'$regex': search_query, '$options': 'i'}}
            ]
        }
        
        users = list(users_col.find(mongo_query).limit(10))
        
        suggestions = []
        for user in users:
            suggestions.append({
                'id': str(user['_id']),
                'name': user.get('name', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'role': user.get('role', '')
            })
        
        return JsonResponse({"success": True, "suggestions": suggestions})
        
    except Exception as e:
        print(f"❌ Error in autocomplete: {e}")
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_user(request):
    """Add new user to MongoDB"""
    try:
        # Parse JSON data
        data = json.loads(request.body.decode("utf-8"))
        users_col = get_mongo_collection("users")
        
        # Validate required fields
        required_fields = ["name", "email", "phone", "role"]
        for field in required_fields:
            if not data.get(field):
                return JsonResponse({
                    "success": False, 
                    "error": f"Missing required field: {field}"
                }, status=400)
        
        # Check if email already exists
        existing_user = users_col.find_one({"email": data["email"]})
        if existing_user:
            return JsonResponse({
                "success": False, 
                "error": "User with this email already exists"
            }, status=400)
        
        # Create new user document
        new_user = {
            "name": data.get("name"),
            "email": data.get("email"),
            "phone": data.get("phone"),
            "role": data.get("role"),
            "jobs": int(data.get("jobs", 0)),
            "status": data.get("status", "active"),
            "joined": datetime.strptime(data.get("joined"), '%Y-%m-%d') if data.get("joined") else datetime.now(),
            "avatar": data.get("avatar", ""),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Insert into MongoDB
        result = users_col.insert_one(new_user)
        
        # Get the inserted document
        inserted_user = users_col.find_one({"_id": result.inserted_id})
        inserted_user["id"] = str(inserted_user["_id"])
        del inserted_user["_id"]
        
        # Format dates for response
        if "created_at" in inserted_user and isinstance(inserted_user["created_at"], datetime):
            inserted_user["created_at"] = inserted_user["created_at"].strftime('%Y-%m-%d %H:%M:%S')
        if "joined" in inserted_user and isinstance(inserted_user["joined"], datetime):
            inserted_user["joined"] = inserted_user["joined"].strftime('%b %d, %Y')
        
        print(f"✅ User added successfully: {inserted_user['email']}")
        return JsonResponse({
            "success": True, 
            "user": inserted_user,
            "message": "User added successfully"
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            "success": False, 
            "error": "Invalid JSON data"
        }, status=400)
    except Exception as e:
        print(f"❌ Error adding user: {e}")
        return JsonResponse({
            "success": False, 
            "error": str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_user(request, user_id):
    """Update user in MongoDB"""
    try:
        data = json.loads(request.body.decode("utf-8"))
        users_col = get_mongo_collection("users")
        
        # Convert string ID to ObjectId
        try:
            obj_id = ObjectId(user_id)
        except:
            return JsonResponse({
                "success": False, 
                "error": "Invalid user ID format"
            }, status=400)
        
        # Check if user exists
        existing_user = users_col.find_one({"_id": obj_id})
        if not existing_user:
            return JsonResponse({
                "success": False, 
                "error": "User not found"
            }, status=404)
        
        # Prepare update data
        update_data = {
            "name": data.get("name"),
            "email": data.get("email"),
            "phone": data.get("phone"),
            "role": data.get("role"),
            "jobs": int(data.get("jobs", 0)),
            "status": data.get("status"),
            "updated_at": datetime.now()
        }
        
        # Handle joined date if provided
        if data.get("joined"):
            update_data["joined"] = datetime.strptime(data.get("joined"), '%Y-%m-%d')
        
        # Remove None values
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        # Update in MongoDB
        result = users_col.update_one(
            {"_id": obj_id},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            # Get updated user
            updated_user = users_col.find_one({"_id": obj_id})
            updated_user["id"] = str(updated_user["_id"])
            del updated_user["_id"]
            
            # Format dates for response
            if "created_at" in updated_user and isinstance(updated_user["created_at"], datetime):
                updated_user["created_at"] = updated_user["created_at"].strftime('%Y-%m-%d %H:%M:%S')
            if "joined" in updated_user and isinstance(updated_user["joined"], datetime):
                updated_user["joined"] = updated_user["joined"].strftime('%b %d, %Y')
            
            print(f"✅ User updated successfully: {updated_user['email']}")
            return JsonResponse({
                "success": True, 
                "user": updated_user,
                "message": "User updated successfully"
            })
        else:
            return JsonResponse({
                "success": False, 
                "error": "No changes made or user not found"
            }, status=400)
            
    except Exception as e:
        print(f"❌ Error updating user: {e}")
        return JsonResponse({
            "success": False, 
            "error": str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_user(request, user_id):
    """Delete user from MongoDB"""
    try:
        users_col = get_mongo_collection("users")
        
        # Convert string ID to ObjectId
        try:
            obj_id = ObjectId(user_id)
        except:
            return JsonResponse({
                "success": False, 
                "error": "Invalid user ID format"
            }, status=400)
        
        # Delete from MongoDB
        result = users_col.delete_one({"_id": obj_id})
        
        if result.deleted_count > 0:
            print(f"✅ User deleted successfully: {user_id}")
            return JsonResponse({
                "success": True, 
                "message": "User deleted successfully"
            })
        else:
            return JsonResponse({
                "success": False, 
                "error": "User not found"
            }, status=404)
            
    except Exception as e:
        print(f"❌ Error deleting user: {e}")
        return JsonResponse({
            "success": False, 
            "error": str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_user_stats(request):
    """Get user statistics for dashboard"""
    try:
        users_col = get_mongo_collection("users")
        
        # Total users count
        total_users = users_col.count_documents({})
        
        # Count by role
        plumbers_count = users_col.count_documents({"role": "plumber"})
        customers_count = users_col.count_documents({"role": "customer"})
        admin_count = users_col.count_documents({"role": "admin"})
        
        # Count by status
        active_users = users_col.count_documents({"status": "active"})
        inactive_users = users_col.count_documents({"status": "inactive"})
        pending_users = users_col.count_documents({"status": "pending"})
        
        # Recent users (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        recent_users = users_col.count_documents({
            "created_at": {"$gte": thirty_days_ago}
        })
        
        # Calculate percentage changes
        previous_month_users = total_users - recent_users
        if previous_month_users > 0:
            growth_percentage = (recent_users / previous_month_users) * 100
        else:
            growth_percentage = 100 if total_users > 0 else 0
        
        stats = {
            'total_users': total_users,
            'plumbers_count': plumbers_count,
            'customers_count': customers_count,
            'admin_count': admin_count,
            'active_users': active_users,
            'inactive_users': inactive_users,
            'pending_users': pending_users,
            'recent_users': recent_users,
            'growth_percentage': round(growth_percentage, 1)
        }
        
        return JsonResponse({"success": True, "stats": stats})
        
    except Exception as e:
        print(f"❌ Error fetching stats: {e}")
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@require_http_methods(["GET"])
def get_filter_options(request):
    """Get available filter options for frontend"""
    try:
        users_col = get_mongo_collection("users")
        
        # Get distinct roles and statuses
        roles = users_col.distinct("role")
        statuses = users_col.distinct("status")
        
        return JsonResponse({
            "success": True,
            "filters": {
                "roles": roles,
                "statuses": statuses
            }
        })
        
    except Exception as e:
        print(f"❌ Error fetching filter options: {e}")
        return JsonResponse({"success": False, "error": str(e)}, status=500)


def custom_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("users:login")