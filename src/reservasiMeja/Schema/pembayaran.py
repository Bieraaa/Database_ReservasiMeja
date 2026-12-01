from pydantic import BaseModel, Field


class BuatTagihanRequest(BaseModel):
    idReservasi: int = Field(gt=0)
    metodePembayaran: str = Field(min_length=1, max_length=20)


class ProsesPembayaranRequest(BaseModel):
    nominalTerverifikasi: int = Field(gt=0)