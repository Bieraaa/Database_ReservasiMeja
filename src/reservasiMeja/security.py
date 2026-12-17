import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

from .database import get_connection

# Pastikan variabel dari .env tersedia sebelum konfigurasi dibaca.
load_dotenv()

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY belum diatur. Tambahkan secret key pada file .env."
    )

if len(SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY terlalu pendek. Gunakan secret random minimal 32 karakter."
    )

if EXPIRE_MINUTES <= 0:
    raise RuntimeError("JWT_EXPIRE_MINUTES harus lebih besar dari 0.")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_admin_token(id_admin: int, username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=EXPIRE_MINUTES)

    payload = {
        "sub": str(id_admin),
        "username": username,
        "role": "admin",
        "exp": expire,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def require_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        if payload.get("role") != "admin":
            raise HTTPException(
                status_code=403,
                detail="Akses hanya untuk admin",
            )

        id_admin = int(payload["sub"])

    except HTTPException:
        raise
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token tidak valid atau sudah kedaluwarsa",
            headers={"WWW-Authenticate": "Bearer"},
        )

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT idAdmin FROM admin WHERE idAdmin = %s AND aktif = TRUE",
            (id_admin,),
        )

        admin = cursor.fetchone()

        if not admin:
            raise HTTPException(
                status_code=401,
                detail="Akun admin tidak aktif",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def create_reservation_token() -> tuple[str, str]:
    """Buat token mentah untuk pelanggan dan hash untuk disimpan di database."""
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return token, token_hash


def verify_reservation_access(
    idReservasi: int,
    x_reservation_token: str = Header(..., alias="X-Reservation-Token"),
):
    """Validasi token yang hanya berlaku untuk satu reservasi."""
    token_hash = hashlib.sha256(
        x_reservation_token.encode("utf-8")
    ).hexdigest()

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT idAkses
            FROM akses_reservasi
            WHERE idReservasi = %s
              AND token_hash = %s
              AND expired_at > NOW()
              AND dicabut = FALSE
            """,
            (idReservasi, token_hash),
        )

        akses = cursor.fetchone()

        if not akses:
            raise HTTPException(
                status_code=403,
                detail="Token tidak valid untuk reservasi ini",
            )

        return True

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
