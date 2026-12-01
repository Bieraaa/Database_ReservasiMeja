from fastapi import APIRouter, HTTPException
import mysql.connector

from ..database import get_connection
from ..Schema.menu import MenuRequest


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

# tambahMenu
@router.post("/tambahMenu")
def tambah_Menu(menu: MenuRequest):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc(
            "tambah_menu",
            [
                menu.namaMenu,
                menu.harga,
                menu.deskripsi
            ]
        )

        return {
            "status": "success",
            "message": "Menu berhasil ditambahkan"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        raise HTTPException(
            status_code=500,
            detail="Gagal menambahkan menu"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()