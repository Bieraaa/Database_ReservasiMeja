from fastapi import HTTPException
import mysql.connector

from ..database import get_connection
from ..Schema.menu import MenuRequest, UpdateMenuRequest
from ..Schema.reservasi import UpdateStatusReservasiRequest
from ..Schema.meja import MejaRequest, UpdateStatusRequest
from ..Schema.pembayaran import ProsesPembayaranRequest, BuatTagihanRequest
from ..Schema.auth import AdminLoginRequest
from ..security import verify_password, create_admin_token


#====================================== Customer ======================================
# Lihat Customer
def lihat_customer():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Memanggil stored procedure
        cursor.callproc("lihatCustomer")

        # Mengambil hasil SELECT dari stored procedure
        customers = []

        for result in cursor.stored_results():
            customers = result.fetchall()

        return {
            "status": "success",
            "message": "Data customer berhasil ditampilkan",
            "data": customers
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil data customer"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

#====================================== Reservasi ======================================

# Update Status Reservasi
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


def melihat_semua_reservasi():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("melihatSemuaReservasi")

        data = []

        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Seluruh data reservasi berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil seluruh data reservasi"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

#====================================== Meja ======================================

# Tambah Meja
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

# Update Status Meja (pengganti hapus meja)
def update_status_meja(idMeja: int, data: UpdateStatusRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection("admin")
        cursor = connection.cursor()

        cursor.callproc("updateStatusMeja", [idMeja, int(data.aktif)])

        return {
            "status": "success",
            "message": "Meja berhasil diaktifkan" if data.aktif else "Meja berhasil dinonaktifkan"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "tidak ditemukan" in str(e.msg):
                raise HTTPException(status_code=404, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal mengubah status meja")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Meja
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


#====================================== Menu ======================================
# tambahMenu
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

        if e.sqlstate == "45000":
            raise HTTPException(
                status_code=400,
                detail=str(e.msg)
            )

        raise HTTPException(
            status_code=500,
            detail="Gagal menambahkan menu"
        )


    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

#Update Menu
def update_menu(idMenu: int, menu: UpdateMenuRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("updateMenu", [
            idMenu,
            menu.namaMenu,
            menu.harga,
            menu.deskripsi
        ])

        return {
            "status": "success",
            "message": "Menu berhasil diperbarui"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Menu tidak ditemukan" in str(e):
                raise HTTPException(status_code=404, detail=str(e.msg))

            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal memperbarui menu")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

# Update Status Menu (pengganti hapus menu)
def update_status_menu(idMenu: int, data: UpdateStatusRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection("admin")
        cursor = connection.cursor()

        cursor.callproc("updateStatusMenu", [idMenu, int(data.aktif)])

        return {
            "status": "success",
            "message": "Menu berhasil diaktifkan" if data.aktif else "Menu berhasil dinonaktifkan"
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "tidak ditemukan" in str(e.msg):
                raise HTTPException(status_code=404, detail=str(e.msg))
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal mengubah status menu")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

# Lihat Semua Menu (admin, termasuk menu nonaktif)
def lihat_semua_menu():
    connection = None
    cursor = None

    try:
        connection = get_connection("admin")
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatSemuaMenu")

        data = []
        for hasil in cursor.stored_results():
            data = hasil.fetchall()

        return {
            "status": "success",
            "message": "Daftar menu berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)
        raise HTTPException(status_code=500, detail="Gagal mengambil daftar menu")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

#Melihat Menu Terlaris
def lihat_menu_terlaris():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatMenuTerlaris")

        data = []

        for hasil in cursor.stored_results():
            data = hasil.fetchall()

        return {
            "status": "success",
            "message": "Data menu terlaris berhasil ditampilkan",
            "data": data
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)
        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil data menu terlaris"
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

#====================================== Pesanan ======================================

# Melihat Orderan
def lihat_orderan():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("lihatOrderan")

        data = []

        for result in cursor.stored_results():
            data = result.fetchall()

        return {
            "status": "success",
            "message": "Seluruh data orderan berhasil ditampilkan",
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

# Buat Tagihan (Admin)
def buat_tagihan(tagihan: BuatTagihanRequest):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("buatTagihan", [
            tagihan.idReservasi,
            tagihan.metodePembayaran
        ])

        return {
            "status": "success",
            "message": "Tagihan berhasil dibuat",
            "data": None
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Reservasi tidak ditemukan" in str(e):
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
            detail="Gagal membuat tagihan"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# Proses Pembayaran (Admin)
def proses_pembayaran(
    idPembayaran: int,
    data: ProsesPembayaranRequest
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.callproc("prosesPembayaran", [
            idPembayaran,
            data.nominalTerverifikasi
        ])

        return {
            "status": "success",
            "message": "Pembayaran berhasil diverifikasi",
            "data": {
                "idPembayaran": idPembayaran,
                "nominalTerverifikasi": data.nominalTerverifikasi
            }
        }

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            if "Pesanan tidak ditemukan" in str(e):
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
            detail="Gagal memproses pembayaran"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# Melihat Pembayaran (Admin)
def melihat_semua_pembayaran():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.callproc("melihatSemuaPembayaran")

        rows = []
        for result in cursor.stored_results():
            rows = result.fetchall()

        return {
            "status": "success",
            "message": "Berhasil mengambil seluruh data pembayaran",
            "data": rows
        }

    finally:
        cursor.close()
        connection.close()

#====================================== Login ======================================

def login_admin(data: AdminLoginRequest):
    connection = None
    cursor = None
    admin = None

    try:
        connection = get_connection("admin")
        cursor = connection.cursor(dictionary=True)

        cursor.callproc("loginAdmin", [data.username])

        for result in cursor.stored_results():
            admin = result.fetchone()

    except mysql.connector.Error as e:
        print("ERROR DATABASE:", e)

        if e.sqlstate == "45000":
            raise HTTPException(status_code=400, detail=str(e.msg))

        raise HTTPException(status_code=500, detail="Gagal login")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()

    if not admin or not verify_password(data.password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="Username atau password salah")

    token = create_admin_token(admin["idAdmin"], admin["username"])

    return {
        "status": "success",
        "message": "Login berhasil",
        "data": {
            "access_token": token,
            "token_type": "bearer"
        }
    }