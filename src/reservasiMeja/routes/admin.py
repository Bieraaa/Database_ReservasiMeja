from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
import mysql.connector

from ..database import get_connection
from ..Schema.menu import MenuRequest
from ..Schema.reservasi import UpdateStatusReservasiRequest
from ..Schema.meja import MejaRequest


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

#====================================== Meja ======================================

# Tambah Meja
@router.post("/tambahMeja")
def tambah_meja(meja: MejaRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("tambahMeja", [
            meja.nomorMeja,
            meja.kapasitasMeja
        ])

        return {
            "status": "success",
            "message": "Meja berhasil ditambahkan"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal menambahkan meja"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# Hapus Meja
@router.delete("/hapusMeja/{nomorMeja}")
def hapus_meja(nomorMeja: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("hapusMeja", [nomorMeja])

        return {
            "status": "success",
            "message": "Meja berhasil dihapus"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Meja tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal menghapus meja"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Meja
@router.get("/lihatMeja")
def lihat_meja():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatMeja")

        data = []

        for hasil in cursor.stored_results():
            data = hasil.fetchall()

        return {
            "status": "success",
            "message": "Daftar meja berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil daftar meja"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Daftar Meja Tersedia
@router.get("/lihatDaftarMeja")
def lihat_daftar_meja(
    waktu_mulai: datetime,
    waktu_selesai: datetime,
    jumlah_orang: int = Query(gt=0)
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatDaftarMeja", [
            waktu_mulai,
            waktu_selesai,
            jumlah_orang
        ])

        data = []

        for hasil in cursor.stored_results():
            data = hasil.fetchall()

        return {
            "status": "success",
            "message": "Daftar meja tersedia berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil daftar meja"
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