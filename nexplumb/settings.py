from pathlib import Path
import os
from dotenv import load_dotenv

# ---------------- Load .env ---------------- #
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# ---------------- Security ---------------- #

SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = os.getenv(
    "ALLOWED_HOSTS",
    "web-app-red-smoke-7594.fly.dev,localhost,127.0.0.1"
).split(",")

CSRF_TRUSTED_ORIGINS = [
    "https://web-app-red-smoke-7594.fly.dev",
    "http://web-app-red-smoke-7594.fly.dev",
]

# ---------------- Stripe Keys ---------------- #
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "")

# ---------------- Installed Apps ---------------- #
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'whitenoise.runserver_nostatic',  # ✅ Add this
    'django.contrib.staticfiles',

    # Your custom apps
    'bookings', 'chat', 'dashboard', 'help', 'inventory', 'maps',
    'payments', 'projects', 'reports', 'reviews', 'services',
    'settings', 'support', 'promotions', 'vendors', 'users', 'website',

    # Third-party
    'rest_framework', 'corsheaders', 'django_extensions', 'channels',
]

# ---------------- Middleware ---------------- #
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # ✅ Add this
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'nexplumb.urls'

# ---------------- Templates ---------------- #
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ---------------- WSGI / ASGI ---------------- #
WSGI_APPLICATION = 'nexplumb.wsgi.application'
ASGI_APPLICATION = 'nexplumb.asgi.application'

# ---------------- Channels (Redis) ---------------- #
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [os.getenv("REDIS_URL", "redis://127.0.0.1:6379")],
        },
    },
}

# ---------------- Database (SQLite) ---------------- #
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# ---------------- Static & Media ---------------- #
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ---------------- Auth ---------------- #
# AUTH_USER_MODEL = 'users.User'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/home'
LOGIN_URL = 'users:login'

# ---------------- Email (Secure) ---------------- #
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ---------------- Defaults ---------------- #
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------- CORS ---------------- #
CORS_ALLOW_ALL_ORIGINS = True
# CORS_ALLOWED_ORIGINS = os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if not DEBUG else []

# ---------------- REST Framework ---------------- #
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.SessionAuthentication'],
}

# ---------------- Sessions ---------------- #
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 1209600

# ---------------- Security (Production) ---------------- #
if not DEBUG:
    # ❌ Disable forced SSL redirect on Railway to avoid redirect loops
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False

    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'

# ---------------- MongoDB ---------------- #
try:
    from nexplumb.mongodb import init_mongo
    mongo_db = init_mongo()
except Exception as e:
    print("⚠️ Mongo init error:", e)
    mongo_db = None

import sys
sys.modules[__name__].mongo_db = mongo_db
