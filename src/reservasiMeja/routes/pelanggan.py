from fastapi import HTTPException, Query
from datetime import datetime
import mysql.connector

from ..database import get_connection
from ..Schema.customer import CustomerRequest
from ..Schema.reservasi import ReservasiRequest
from ..Schema.pesanan import BuatPesananRequest

#====================================== Customer ======================================
# Tambah Customer
def tambah_customer(customer: CustomerRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        hasil = cursor.callproc(
            "tambah_customer",
            [
                customer.nama,
                customer.nomor_telepon,
                str(customer.email),
                0  # Parameter OUT p_idCustomer
            ]
        )

        # Mengambil hasil parameter OUT
        id_customer = hasil[3]

        return {
            "status": "success",
            "message": "Customer berhasil ditambahkan",
            "data": {
                "idCustomer": id_customer,
                "nama": customer.nama,
                "nomor_telepon": customer.nomor_telepon,
                "email": str(customer.email)
            }
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        # Email duplikat
        if e.errno == 1062 or (
            e.sqlstate == "45000"
            and "Email sudah terdaftar" in str(e.msg)
        ):
            raise HTTPException(
                status_code=409,
                detail="Email sudah terdaftar"
            )

        # Error validasi dari stored procedure
        if e.sqlstate == "45000":
            raise HTTPException(
                status_code=400,
                detail=e.msg
            )

        raise HTTPException(
            status_code=500,
            detail="Gagal menambahkan customer"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

#Update Customer
def update_customer(
    idCustomer: int,
    customer: CustomerRequest
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc(
            "updateCustomer",
            [
                idCustomer,
                customer.nama,
                customer.nomor_telepon,
                customer.email
            ]
        )

        return {
            "status": "success",
            "message": "Data customer berhasil diperbarui"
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
            detail="Gagal memperbarui data customer"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Profil Customer
def lihat_profil_customer(email: str = Query(...)):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc(
            "lihatProfilCustomer",
            [email]
        )

        customer = []

        for result in cursor.stored_results():
            customer = result.fetchall()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer tidak ditemukan"
            )

        return {
            "status": "success",
            "message": "Profil customer berhasil ditampilkan",
            "data": customer[0]
        }

    except HTTPException:
        raise

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            raise HTTPException(
                status_code=400,
                detail=e.msg
            )

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil profil customer"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
            
#====================================== Reservasi ======================================
# Buat Reservasi
def buat_reservasi(reservasi: ReservasiRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        hasil = cursor.callproc("buat_Reservasi", [
            reservasi.idCustomer,
            reservasi.waktu_mulai,
            reservasi.waktu_selesai,
            reservasi.jumlah_orang,
            0
        ])

        id_reservasi = hasil[4]

        return {
            "status": "success",
            "message": "Reservasi berhasil dibuat",
            "data": {
                "idReservasi": id_reservasi
            }
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Customer tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal membuat reservasi"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Daftar Meja Tersedia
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
#Melihat Menu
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

#====================================== Pesanan ======================================

# Buat Pesanan
def buat_pesanan(pesanan: BuatPesananRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        hasil = cursor.callproc("buat_pesanan", [
            pesanan.idReservasi,
            pesanan.idMenu,
            pesanan.kuantitas,
            0
        ])

        id_order = hasil[3]

        return {
            "status": "success",
            "message": "Pesanan berhasil dibuat",
            "data": {
                "idOrder": id_order
            }
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Reservasi tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            if "Menu tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(
            status_code=500,
            detail="Gagal membuat pesanan"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()