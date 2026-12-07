from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
import mysql.connector

from ..database import get_connection
from ..Schema.respons import ApiResponse

from ..Schema.menu import MenuResponse
from ..Schema.customer import CustomerRequest
from ..Schema.reservasi import ReservasiRequest
from ..Schema.pesanan import BuatPesananRequest


def register_routes(router: APIRouter):

#====================================== Customer ======================================
    # Tambah Customer
    @router.post("/tambahCustomer", status_code=201)
    def tambah_customer(customer: CustomerRequest):

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.callproc(
                "tambah_customer",
                [
                    customer.nama,
                    customer.nomor_telepon,
                    customer.email
                ]
            )

            return {
                "status": "success",
                "message": "Customer berhasil ditambahkan"
            }

        except mysql.connector.Error as e:
            print("ERROR DATABASE:", e)

            if e.sqlstate == "45000":
                if "Email sudah terdaftar" in str(e):
                    raise HTTPException(
                        status_code=409,
                        detail="Email sudah terdaftar"
                    )

                raise HTTPException(
                    status_code=400,
                    detail=str(e.msg)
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
    @router.put("/updateCustomer/{idCustomer}")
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

    #====================================== Reservasi ======================================
    # Buat Reservasi
    @router.post("/buatReservasi")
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

    #====================================== Pesanan ======================================

    # Buat Pesanan
    @router.post("/buatPesanan")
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


    # Melihat Orderan
    @router.get("/lihatOrderan")
    def lihat_orderan():
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.callproc("lihatOrderan")

            data = []

            for hasil in cursor.stored_results():
                data = hasil.fetchall()

            return {
                "status": "success",
                "message": "Data orderan berhasil ditampilkan",
                "data": data
            }

        except mysql.connector.Error as e:
            print("ERROR DATABASE:", e)

            raise HTTPException(
                status_code=500,
                detail="Gagal mengambil data orderan"
            )

        finally:
            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    #====================================== Pembayaran ======================================
    @router.get("/melihatPembayaran")
    def melihat_pembayaran():
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.callproc("melihatPembayaran")

            data = []

            for hasil in cursor.stored_results():
                data = hasil.fetchall()

            return {
                "status": "success",
                "message": "Data pembayaran berhasil ditampilkan",
                "data": data
            }

        except mysql.connector.Error as e:
            print("ERROR DATABASE:", e)

            raise HTTPException(
                status_code=500,
                detail="Gagal mengambil data pembayaran"
            )

        finally:
            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()