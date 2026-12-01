from fastapi import APIRouter, HTTPException
import mysql.connector

from ..database import get_connection
from ..Schema.menu import MenuResponse
from ..Schema.respons import ApiResponse

router = APIRouter(
    prefix="/pelanggan",
    tags=["Pelanggan"]
)

#Melihat Menu
@router.get(
    "/lihatmenu",
    response_model=ApiResponse[list[MenuResponse]]
)
def melihat_menu():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("melihatMenu")

        data = []

        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Daftar menu berhasil diambil",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil daftar menu"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

