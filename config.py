# DB_CONFIG = {
#     "host": "localhost",
#     "user": "root",
#     "password": "Harsh@_8961",
#     "database": "hostelcare"
# }

# SECRET_KEY = "hostelcare-secret-key-change-later"

import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from .env file")

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}