import os
import jwt
import secrets
import hashlib
import mysql.connector

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .database import get_connection

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


#====================================== Admin ======================================

def hash_password(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hashed: str):
    return password_hash.verify(password, hashed)


def create_admin_token(id_admin: int, username: str):
    expire = datetime.now(timezone.utc) + timedelta(minutes=EXPIRE_MINUTES)

    payload = {
        "sub": str(id_admin),
        "username": username,
        "role": "admin",
        "exp": expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def require_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        id_admin = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Token tidak valid atau sudah kedaluwarsa")

    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Akses hanya untuk admin")

    connection = None
    cursor = None
    admin = None

    try:
        connection = get_connection("admin")
        cursor = connection.cursor(dictionary=True)

        # Cek admin masih aktif lewat procedure (bukan SELECT)
        cursor.callproc("cekAdminAktif", [id_admin])

        for result in cursor.stored_results():
            admin = result.fetchone()

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)
        raise HTTPException(status_code=500, detail="Gagal memeriksa akun admin")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    if not admin:
        raise HTTPException(status_code=401, detail="Akun admin tidak aktif")

    return payload


#====================================== Pelanggan ======================================
# Pelanggan tidak login. Token dibuat saat reservasi, lalu disimpan di cookie browser.
# Database hanya menyimpan HASH token. Token dicek di dalam stored procedure.

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_reservation_token():
    # 20 digit angka acak, contoh: 48203917562049183756
    token = "".join(secrets.choice("0123456789") for _ in range(20))
    return token, hash_token(token)


def ambil_token_hash(request: Request, idReservasi: int) -> str:
    # 1. cookie dari browser (otomatis), 2. header X-Reservation-Token (cadangan)
    token = (
        request.cookies.get(f"reservasi_{idReservasi}")
        or request.headers.get("X-Reservation-Token")
    )

    if not token:
        raise HTTPException(status_code=401, detail="Token reservasi tidak ditemukan")

    return hash_token(token)

#====

def ambil_token(request: Request, idReservasi: int) -> str:
    # 1. cookie dari browser (otomatis), 2. header X-Reservation-Token (cadangan)
    token = (
        request.cookies.get(f"reservasi_{idReservasi}")
        or request.headers.get("X-Reservation-Token")
    )

    if not token:
        raise HTTPException(status_code=401, detail="Token reservasi tidak ditemukan")

    return token


def ambil_token_hash(request: Request, idReservasi: int) -> str:
    return hash_token(ambil_token(request, idReservasi))