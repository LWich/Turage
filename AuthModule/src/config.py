import os 
from datetime import timedelta

from dotenv import load_dotenv

DEBUG = os.getenv('DEBUG', False)

if DEBUG: 
    load_dotenv(dotenv_path='./.env.dev')

PORT = 8000
if DEBUG:
    PORT = 8001

HOST = '0.0.0.0'
if DEBUG:
    HOST = 'localhost'

TOKEN_EXPIRE_IN = timedelta(hours=1)
REFRESH_TOKEN_EXPIRE_IN = timedelta(days=30)

USER_SERVICE = 'http://users:8000/users'

VK_OAUTH_ENDPOINT = 'https://oauth.vk.com'
VK_API_ENDPOINT = 'https://api.vk.com'

API_VERSION = "5.131"

CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')

if DEBUG:
    REDIRECT_URL = 'https://oauth.vk.com/blank.html'
else:
    REDIRECT_URL = 'https://prisons-day.ru/auth/callback'

SCOPE = 65538

SECRET_KEY = os.getenv('SECRET_KEY')

if DEBUG:
    SUCCESS_REDIRECT_URL = 'https://example.com'
else:
    SUCCESS_REDIRECT_URL = 'https://prisons-day.ru/auth/success'

def get_async_postgres_url() -> str:
    host = os.environ.get('DB_HOST', 'localhost')
    port = 5432
    password = os.environ.get('DB_PASSWORD', '12345678')
    user = os.environ.get('DB_USER')
    db_name = os.environ.get('DB_NAME')
    return f'postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}'

def get_postgres_url() -> str:
    host = os.environ.get('DB_HOST', 'localhost')
    port = 5432
    password = os.environ.get('DB_PASSWORD', '12345678')
    user = os.environ.get('DB_USER')
    db_name = os.environ.get('DB_NAME')
    return f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}'