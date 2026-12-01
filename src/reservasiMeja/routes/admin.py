from fastapi import APIRouter, HTTPException
import mysql.connector

from ..database import get_connection
from ..Schema.menu import MenuRequest
from ..Schema.reservasi import UpdateStatusReservasiRequest


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

#====================================== Customer ======================================
# Hapus Customer
@router.delete("/hapusCustomer/{idCustomer}")
def hapus_customer(idCustomer: int):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc(
            "hapusCustomer",
            [idCustomer]
        )

        return {
            "status": "success",
            "message": "Customer berhasil dihapus"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Customer tidak ditemukan" in str(e):
                raise HTTPException(
                    status_code=404,
                    detail=str(e.msg)
                )

            raise HTTPException(
                status_code=400,
                detail=str(e.msg)
            )

        raise HTTPException(
            status_code=500,
            detail="Gagal menghapus customer"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

#====================================== Reservasi ======================================

# Update Status Reservasi
@router.put("/updateStatusReservasi/{idReservasi}")
def update_status_reservasi(
    idReservasi: int,
    data: UpdateStatusReservasiRequest
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("updateStatusReservasi", [
            idReservasi,
            data.statusBaru
        ])

        return {
            "status": "success",
            "message": "Status reservasi berhasil diperbarui"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Reservasi tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal memperbarui status reservasi"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# Melihat Reservasi
@router.get("/melihatReservasi")
def melihat_reservasi(namaCustomer: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("melihatReservasi", [namaCustomer])

        data = []

        for hasil in cursor.stored_results():
            data = hasil.fetchall()

        return {
            "status": "success",
            "message": "Data reservasi berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)
        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil data reservasi"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


#====================================== Menu ======================================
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