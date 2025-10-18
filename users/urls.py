from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views

app_name = "users"

urlpatterns = [
    # Normal Views
    path("", views.users, name="users"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.custom_logout, name="logout"),

    # Password Reset (Forgot Password)
    path(
        "password_reset/",
        auth_views.PasswordResetView.as_view(
            template_name="registration/password_reset.html",
            email_template_name="registration/password_reset_email.html",  # ✅ our override
            success_url="/accounts/password_reset/done/",
        ),
        name="password_reset",
    ),
    path(
        "password_reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="registration/password_reset_confirm.html",
            success_url="/accounts/reset/done/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),

    # API Endpoints
    path("api/users/", views.get_users, name="get_users"),
    path("api/users/autocomplete/", views.get_users_autocomplete, name="get_users_autocomplete"),
    path("api/users/add/", views.add_user, name="add_user"),
    path("api/users/update/<str:user_id>/", views.update_user, name="update_user"),
    path("api/users/delete/<str:user_id>/", views.delete_user, name="delete_user"),
    path("api/users/stats/", views.get_user_stats, name="get_user_stats"),
    path("api/users/filter-options/", views.get_filter_options, name="get_filter_options"),
]