from pydantic import BaseModel, Field


class BuatPesananRequest(BaseModel):
    idReservasi: int = Field(gt=0)
    idMenu: int = Field(gt=0)
    kuantitas: int = Field(gt=0)
