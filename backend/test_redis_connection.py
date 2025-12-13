import os
from dotenv import load_dotenv
import redis

load_dotenv('.env.analysis')

redis_url = os.getenv('CELERY_BROKER_URL')
print(f"Testing connection to: {redis_url}")

try:
    r = redis.from_url(redis_url)
    r.ping()
    print("Successfully connected to Redis!")
except Exception as e:
    print(f"Failed to connect to Redis: {e}")
