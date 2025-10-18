from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from website import views as website_views

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Root → redirect home
    path("", lambda request: redirect("home")),
    path("home/", website_views.home, name="home"),

    # ✅ Custom Users app (auth urls removed)
    path("accounts/", include(("users.urls", "users"), namespace="users")),

    # Dashboard
    path("dashboard/", include(("dashboard.urls", "dashboard"), namespace="dashboard")),

    # Other apps...
    path("services/", include(("services.urls", "services"), namespace="services")),
    path("bookings/", include(("bookings.urls", "bookings"), namespace="bookings")),
    path("projects/", include(("projects.urls", "projects"), namespace="projects")),
    path("payments/", include(("payments.urls", "payments"), namespace="payments")),
    path("chat/", include(("chat.urls", "chat"), namespace="chat")),
    path("maps/", include(("maps.urls", "maps"), namespace="maps")),
    path("inventory/", include(("inventory.urls", "inventory"), namespace="inventory")),
    path("reports/", include(("reports.urls", "reports"), namespace="reports")),
    path("support/", include(("support.urls", "support"), namespace="support")),
    path("settings/", include(("settings.urls", "settings"), namespace="settings")),
    path("help/", include(("help.urls", "help"), namespace="help")),
    path("earnings/", include(("earnings.urls", "earnings"), namespace="earnings")),
    path("categories/", include(("categories.urls", "categories"), namespace="categories")),
    path("promotions/", include(("promotions.urls", "promotions"), namespace="promotions")),
    path("vendors/", include(("vendors.urls", "vendors"), namespace="vendors")),
]
