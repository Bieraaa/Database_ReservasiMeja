import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# admin     -> api_admin     (role admin, hanya EXECUTE procedure admin)
# pelanggan -> api_pelanggan (role pelanggan, hanya EXECUTE procedure pelanggan)
AKUN_DATABASE = {
    "admin": ("DB_ADMIN_USER", "DB_ADMIN_PASSWORD"),
    "pelanggan": ("DB_PELANGGAN_USER", "DB_PELANGGAN_PASSWORD"),
}


def get_connection(peran: str):
    user_env, password_env = AKUN_DATABASE[peran]

    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv(user_env),
        password=os.getenv(password_env),
        database=os.getenv("DB_NAME")
    )