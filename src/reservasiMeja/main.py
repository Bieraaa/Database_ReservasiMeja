from fastapi import FastAPI, Depends

from .routes import admin, pelanggan
from .Schema.respons import ApiResponse
from .Schema.menu import MenuResponse
from .security import require_admin

tags_metadata = [
    {
        "name": "Auth",
        "description": "Login admin."
    },
    {
        "name": "Admin",
        "description": "Endpoint untuk mengelola customer, reservasi, meja, menu, pesanan, dan pembayaran."
    },
    {
        "name": "Pelanggan",
        "description": "Endpoint untuk melakukan reservasi, melihat informasi, memesan menu, dan melihat pembayaran."
    }
]

app = FastAPI(
    title="API Reservasi Meja",
    description="API untuk sistem reservasi meja dan pemesanan menu.",
    version="1.0.0",
    openapi_tags=tags_metadata
)

ADMIN_ONLY = [Depends(require_admin)]


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "API Reservasi Meja berhasil dijalankan"
    }

#====================================== Login ======================================
app.post("/admin/login", tags=["Auth"])(admin.login_admin)

#====================================== ADMIN ======================================

# 1. Customer
app.get("/lihatCustomer", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.lihat_customer)

# 2. Reservasi
app.get("/melihatSemuaReservasi", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.melihat_semua_reservasi)
app.put("/updateStatusReservasi/{idReservasi}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.update_status_reservasi)

# 3. Meja
app.get("/lihatMeja", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.lihat_meja)
app.post("/tambahMeja", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.tambah_meja)
app.put("/updateStatusMeja/{idMeja}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.update_status_meja)

# 4. Menu
app.get("/lihatSemuaMenu", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.lihat_semua_menu)
app.post("/tambahMenu", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.tambah_Menu)
app.put("/updateMenu/{idMenu}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.update_menu)
app.put("/updateStatusMenu/{idMenu}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.update_status_menu)
app.get("/lihatMenuTerlaris", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.lihat_menu_terlaris)

# 5. Pesanan
app.get("/lihatOrderan", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.lihat_orderan)
app.put("/updateStatusPesanan/{idorderDetail}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.update_status_pesanan)

# 6. Pembayaran
app.post("/buatTagihan", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.buat_tagihan)
app.put("/prosesPembayaran/{idReservasi}", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.proses_pembayaran)
app.get("/melihatSemuaPembayaran", tags=["Admin"], dependencies=ADMIN_ONLY)(admin.melihat_semua_pembayaran)

#====================================== PELANGGAN ======================================

# 1. Customer
app.post("/tambahCustomer", status_code=201, tags=["Pelanggan"])(pelanggan.tambah_customer)
app.get("/lihatProfilCustomer", tags=["Pelanggan"])(pelanggan.lihat_profil_customer)

# 2. Informasi meja dan menu
app.get("/lihatDaftarMeja", tags=["Pelanggan"])(pelanggan.lihat_daftar_meja)
app.get("/melihatMenu", response_model=ApiResponse[list[MenuResponse]], tags=["Pelanggan"])(pelanggan.melihat_menu)

# 3. Reservasi
app.post("/buatReservasi", status_code=201, tags=["Pelanggan"])(pelanggan.buat_reservasi)
app.get("/melihatReservasi/{idReservasi}", tags=["Pelanggan"])(pelanggan.melihat_reservasi)

# 4. Pesanan
app.post("/buatPesanan", status_code=201, tags=["Pelanggan"])(pelanggan.buat_pesanan)
app.get("/lihatOrderanReservasi/{idReservasi}", tags=["Pelanggan"])(pelanggan.lihat_orderan_reservasi)

# 5. Pembayaran
app.get("/melihatPembayaran/{idReservasi}", tags=["Pelanggan"])(pelanggan.melihat_pembayaran)