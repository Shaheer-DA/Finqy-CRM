import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Database Config
DB_CONFIG = {
    'user': os.getenv('DB_USER'),
    'pass': os.getenv('DB_PW'),
    'host': os.getenv('DB_HOST'),
    'port': os.getenv('PORT', '5432'),
    'name': os.getenv('DB_NAME')
}

# Admin Credentials
ADMIN_USER = os.getenv('ADMIN_USER', 'admin')
ADMIN_PASS = os.getenv('ADMIN_PASS', 'finqy2025')