from pydantic import BaseModel, Field


class MejaRequest(BaseModel):
    nomorMeja: str = Field(min_length=1, max_length=255)
    kapasitasMeja: int = Field(gt=0)


class UpdateStatusRequest(BaseModel):
    aktif: bool   # true = aktif, false = nonaktif (pengganti hapus)