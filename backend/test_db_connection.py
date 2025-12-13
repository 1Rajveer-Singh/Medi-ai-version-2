import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("DATABASE_URL")
# Remove +asyncpg
url = url.replace("+asyncpg", "")

print(f"Connecting to: {url}")

try:
    conn = psycopg2.connect(url)
    print("Success!")
    conn.close()
except Exception as e:
    print(f"Failed: {e}")
