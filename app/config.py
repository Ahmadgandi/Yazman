import os


class Config:
    SECRET_KEY = os.environ.get(
        'SECRET_KEY', 'yazman-secret-change-this-in-production')

    DB_HOST = os.environ.get('DB_HOST',     'localhost')
    DB_USER = os.environ.get('DB_USER',     'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME',     'yazman_db')
    DB_PORT = int(os.environ.get('DB_PORT', 3306))

    UPLOAD_FOLDER = os.path.join(
        os.path.dirname(__file__), 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # ----------------------------------------------------------------
# Paystack
# ----------------------------------------------------------------
PAYSTACK_PUBLIC_KEY = 'pk_test_your_key_here'
PAYSTACK_SECRET_KEY = 'sk_test_your_key_here'

# Replace with real number (no + sign, no spaces)
WHATSAPP_NUMBER = '2348000000000'

PERMANENT_SESSION_LIFETIME = 86400  # Session lasts 24 hours
