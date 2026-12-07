from fastapi import FastAPI, APIRouter
from .routes import admin, pelanggan

app = FastAPI(
    title="API Reservasi Meja",
    description="API untuk Admin dan Pelanggan",
    version="1.0.0",
    swagger_ui_parameters={
        "operationsSorter": "method",
        "tagsSorter": "alpha"
    }
)
admin_router = APIRouter(prefix="/admin", tags=["Admin"])
pelanggan_router = APIRouter(prefix="/pelanggan", tags=["Pelanggan"])

admin.register_routes(admin_router)
pelanggan.register_routes(pelanggan_router)

app.include_router(admin_router)
app.include_router(pelanggan_router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "API Reservasi Meja berhasil dijalankan"
    }