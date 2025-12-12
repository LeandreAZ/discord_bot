from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling
import os

load_dotenv()

# List of required environment variables
vars = ["DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME"]

# Check variables
for var in vars:
    if not os.getenv(var):
        print(f"Missing environment variables: {var}")

try:
    database_config = {
        "host": os.getenv("DB_HOST"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_NAME"),
    }

    pool = pooling.MySQLConnectionPool(
        pool_name="pool_bot",
        pool_size=20,
        **database_config
    )

except Exception as error:
    print(f"Impossible to create pool: {error}")
    pool = None

def get_connection():
    if pool is None:
        return None
    return pool.get_connection()