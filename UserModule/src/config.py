import os 
import json

from dotenv import load_dotenv


DEBUG = os.getenv('DEBUG', False)
if DEBUG:
    env_file = os.path.join(os.path.dirname(__file__), '..', '..', '.env.dev')
    load_dotenv(env_file)

HOST = '0.0.0.0'
if DEBUG:
    HOST='localhost'

VK_API_ENDPOINT = 'https://api.vk.com'

API_VERSION = "5.131"

SECRET_KEY = os.getenv('SECRET_KEY')
HASH_SALT = os.getenv('HASH_SALT')
root_username = os.getenv('ROOT_USERNAME')
root_password = os.getenv('ROOT_PASSWORD')

CARD_CHANCE = 0.6

MEDIA_PATH = './media/'

def get_zapret_jail_id() -> int:
    with open('data/data.json', 'r') as f:
        data = json.load(f)
    return data['zapret']['jail_id']

def get_postgres_async_url() -> str:
    host = os.environ.get('DB_HOST', 'localhost')
    port = 5432
    password = os.environ.get('DB_PASSWORD', '12345678')
    user = os.environ.get('DB_USER')
    db_name = os.environ.get('DB_NAME', 'test')
    return f'postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}'

def get_postgres_url() -> str:
    host = os.environ.get('DB_HOST', 'localhost')
    port = 5432
    password = os.environ.get('DB_PASSWORD', '12345678')
    user = os.environ.get('DB_USER')
    db_name = os.environ.get('DB_NAME')
    return f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}'

def get_redis_url() -> str:
    port = os.getenv('REDIS_PORT')
    host = os.getenv('REDIS_HOST')
    return f'redis://{host}:{port}/redis'
