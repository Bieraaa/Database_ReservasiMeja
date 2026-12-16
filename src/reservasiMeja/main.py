from fastapi import FastAPI

from .routes import admin, pelanggan
from .Schema.respons import ApiResponse
from .Schema.menu import MenuResponse

app = FastAPI(
    title="API Reservasi Meja",
    description="API untuk Admin dan Pelanggan",
    version="1.0.0",
    swagger_ui_parameters={
        "operationsSorter": "method",
        "tagsSorter": "alpha"
    }
)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "API Reservasi Meja berhasil dijalankan"
    }


# Semua endpoint ada di sini (satu endpoint untuk satu procedure).
# Fungsi (def) untuk setiap endpoint tetap ada di routes/admin.py dan routes/pelanggan.py.

#====================================== Customer ======================================
app.post("/tambahCustomer",status_code=201,tags=["Customer"])(pelanggan.tambah_customer)
app.put("/updateCustomer/{idCustomer}", tags=["Customer"])(pelanggan.update_customer)
app.delete("/hapusCustomer/{idCustomer}", tags=["Customer"])(admin.hapus_customer)
app.get("/lihatCustomer",tags=["Customer"])(admin.lihat_customer)
app.get("/lihatProfilCustomer",tags=["Customer"])(pelanggan.lihat_profil_customer)

#====================================== Reservasi ======================================
app.post("/buatReservasi", tags=["Reservasi"])(pelanggan.buat_reservasi)
app.get("/melihatReservasi", tags=["Reservasi"])(admin.melihat_reservasi)
app.put("/updateStatusReservasi/{idReservasi}", tags=["Reservasi"])(admin.update_status_reservasi)

#====================================== Meja ======================================
app.post("/tambahMeja", tags=["Meja"])(admin.tambah_meja)
app.delete("/hapusMeja/{idMeja}",tags=["Meja"])(admin.hapus_meja)
app.get("/lihatMeja", tags=["Meja"])(admin.lihat_meja)
app.get("/lihatDaftarMeja", tags=["Meja"])(pelanggan.lihat_daftar_meja)

#====================================== Menu ======================================
app.post("/tambahMenu", tags=["Menu"])(admin.tambah_Menu)
app.put("/updateMenu/{idMenu}", tags=["Menu"])(admin.update_menu)
app.delete("/hapusMenu/{idMenu}", tags=["Menu"])(admin.hapus_menu)
app.get("/melihatMenu",response_model=ApiResponse[list[MenuResponse]],tags=["Menu"])(pelanggan.melihat_menu)
app.get("/lihatMenuTerlaris", tags=["Menu"])(admin.lihat_menu_terlaris)

#====================================== Pesanan ======================================
app.post("/buatPesanan", tags=["Pesanan"])(pelanggan.buat_pesanan)
app.get("/lihatOrderan", tags=["Pesanan"])(admin.lihat_orderan)

#====================================== Pembayaran ======================================
app.post("/buatTagihan", tags=["Pembayaran"])(admin.buat_tagihan)
app.put("/prosesPembayaran/{idPembayaran}", tags=["Pembayaran"])(admin.proses_pembayaran)
app.get("/melihatPembayaran", tags=["Pembayaran"])(admin.melihat_pembayaran)