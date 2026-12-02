
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from .env file")

SSL_CA = (
    "/etc/secrets/isrgrootx1.pem"
    if os.path.exists("/etc/secrets/isrgrootx1.pem")
    else os.path.join(os.path.dirname(__file__), "isrgrootx1.pem")
)

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "port": 4000,
    "ssl_ca": SSL_CA,
    "ssl_verify_cert": True
}

print("DB_USER VALUE:", repr(DB_CONFIG["user"]))
