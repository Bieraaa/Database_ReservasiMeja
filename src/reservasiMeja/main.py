from fastapi import FastAPI
from .routes import admin, pelanggan

app = FastAPI(
    title="API Reservasi Meja",
    description="API untuk Admin dan Pelanggan",
    version="1.0.0"
)

app.include_router(admin.router)
app.include_router(pelanggan.router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "API Reservasi Meja berhasil dijalankan"
    }