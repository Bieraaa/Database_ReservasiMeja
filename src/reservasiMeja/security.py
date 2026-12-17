import os
import jwt


from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
from fastapi import HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import secrets
import hashlib

from .database import get_connection

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


def hash_password(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hashed: str):
    return password_hash.verify(password, hashed)


def create_admin_token(id_admin: int, username: str):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=EXPIRE_MINUTES
    )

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
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("role") != "admin":
            raise HTTPException(
                status_code=403,
                detail="Akses hanya untuk admin"
            )

        id_admin = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token tidak valid atau sudah kedaluwarsa"
        )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT idAdmin FROM admin WHERE idAdmin = %s AND aktif = TRUE",
            (id_admin,)
        )

        admin = cursor.fetchone()

        if not admin:
            raise HTTPException(
                status_code=401,
                detail="Akun admin tidak aktif"
            )

        return payload

    finally:
        cursor.close()
        connection.close()

def create_reservation_token():
    token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    return token, token_hash

def verify_reservation_access(
    idReservasi: int,
    x_reservation_token: str = Header(...)
):
    token_hash = hashlib.sha256(
        x_reservation_token.encode()
    ).hexdigest()

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT idAkses
            FROM akses_reservasi
            WHERE idReservasi = %s
            AND token_hash = %s
            AND expired_at > NOW()
            AND dicabut = FALSE
            """,
            (idReservasi, token_hash)
        )

        akses = cursor.fetchone()

        if not akses:
            raise HTTPException(
                status_code=403,
                detail="Token tidak valid untuk reservasi ini"
            )

        return True

    finally:
        cursor.close()
        connection.close()