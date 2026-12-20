from fastapi import HTTPException, Query, Request, Response
from datetime import datetime, timedelta
import mysql.connector
import json

from ..database import get_connection
from ..Schema.customer import CustomerRequest
from ..Schema.reservasi import ReservasiRequest
from ..Schema.pesanan import PesananRequest
from ..security import create_reservation_token, ambil_token_hash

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
# Buat Reservasi -> dapat idReservasi + token (token disimpan di cookie)
def buat_reservasi(reservasi: ReservasiRequest, response: Response):
    connection = None
    cursor = None

    token, token_hash = create_reservation_token()

    try:
        connection = get_connection("pelanggan")
        cursor = connection.cursor()

        hasil = cursor.callproc("buat_Reservasi", [
            reservasi.idCustomer,
            reservasi.waktu_mulai,
            reservasi.waktu_selesai,
            reservasi.jumlah_orang,
            token_hash,
            0  # OUT p_idReservasi
        ])

        id_reservasi = hasil[5]

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Customer tidak ditemukan" in str(e.msg):
                raise HTTPException(status_code=404, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal membuat reservasi")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    # Simpan token di cookie browser, berlaku sampai 1 hari setelah reservasi selesai
    berlaku_sampai = reservasi.waktu_selesai.replace(tzinfo=None) + timedelta(days=1)
    detik = max(int((berlaku_sampai - datetime.now()).total_seconds()), 0)

    response.set_cookie(
        key=f"reservasi_{id_reservasi}",
        value=token,
        max_age=detik,
        httponly=True,
        samesite="lax"
    )

    return {
        "status": "success",
        "message": "Reservasi berhasil dibuat",
        "data": {
            "idReservasi": id_reservasi,
            "reservation_token": token
        }
    }

# Melihat reservasi sendiri (wajib token)
def melihat_reservasi(idReservasi: int, request: Request):
    token_hash = ambil_token_hash(request, idReservasi)

    connection = None
    cursor = None

    try:
        connection = get_connection("pelanggan")
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("melihatReservasi", [idReservasi, token_hash])

        data = []
        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Data reservasi berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Akses ditolak" in str(e.msg):
                raise HTTPException(status_code=403, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal mengambil data reservasi")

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
# Melihat Menu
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

# Buat Pesanan (wajib token)
def buat_pesanan(pesanan: PesananRequest, request: Request):
    token_hash = ambil_token_hash(request, pesanan.idReservasi)

    connection = None
    cursor = None

    try:
        connection = get_connection("pelanggan")
        cursor = connection.cursor()

        detail_json = json.dumps([
            {"idMenu": item.idMenu, "kuantitas": item.kuantitas}
            for item in pesanan.detail
        ])

        hasil = cursor.callproc("buat_pesanan", [
            pesanan.idReservasi,
            token_hash,
            detail_json,
            0  # OUT p_idOrder
        ])

        id_order = hasil[3]

        return {
            "status": "success",
            "message": "Pesanan berhasil dibuat",
            "data": {
                "idOrder": id_order,
                "idReservasi": pesanan.idReservasi,
                "detail": [
                    {"idMenu": item.idMenu, "kuantitas": item.kuantitas}
                    for item in pesanan.detail
                ]
            }
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Akses ditolak" in str(e.msg):
                raise HTTPException(status_code=403, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal membuat pesanan")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

# Melihat pesanan sendiri (wajib token)
def lihat_orderan_reservasi(idReservasi: int, request: Request):
    token_hash = ambil_token_hash(request, idReservasi)

    connection = None
    cursor = None

    try:
        connection = get_connection("pelanggan")
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatOrderanReservasi", [idReservasi, token_hash])

        data = []
        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Data orderan reservasi berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Akses ditolak" in str(e.msg):
                raise HTTPException(status_code=403, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal mengambil data orderan")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

#====================================== Pembayaran ======================================

# Melihat pembayaran sendiri (wajib token)
def melihat_pembayaran(idReservasi: int, request: Request):
    token_hash = ambil_token_hash(request, idReservasi)

    connection = None
    cursor = None

    try:
        connection = get_connection("pelanggan")
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("melihatPembayaranCustomer", [idReservasi, token_hash])

        data = []
        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Berhasil mengambil data pembayaran",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Akses ditolak" in str(e.msg):
                raise HTTPException(status_code=403, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal mengambil data pembayaran")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()