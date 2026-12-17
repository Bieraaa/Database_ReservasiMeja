from fastapi import HTTPException
from ..database import get_connection
from ..Schema.auth import AdminLoginRequest
from ..security import verify_password, create_admin_token


def login_admin(data: AdminLoginRequest):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT idAdmin, username, password_hash
            FROM admin
            WHERE username = %s AND aktif = TRUE
            """,
            (data.username,)
        )

        admin = cursor.fetchone()

        if not admin:
            raise HTTPException(
                status_code=401,
                detail="Username atau password salah"
            )

        if not verify_password(
            data.password,
            admin["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Username atau password salah"
            )

        token = create_admin_token(
            admin["idAdmin"],
            admin["username"]
        )

        return {
            "status": "success",
            "message": "Login berhasil",
            "data": {
                "access_token": token,
                "token_type": "bearer"
            }
        }

    finally:
        cursor.close()
        connection.close()