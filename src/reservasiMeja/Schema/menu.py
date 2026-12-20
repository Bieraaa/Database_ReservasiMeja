from typing import Optional
from pydantic import BaseModel, Field


class MenuResponse(BaseModel):
    idMenu: int
    namaMenu: str
    harga: int
    deskripsi: Optional[str] = None


class MenuRequest(BaseModel):
    namaMenu: str = Field(min_length=1, max_length=255)
    harga: int = Field(gt=0)
    deskripsi: str = Field(max_length=255)


class UpdateMenuRequest(BaseModel):
    namaMenu: str = Field(min_length=1, max_length=255)
    harga: int = Field(gt=0)
    deskripsi: str = Field(max_length=255)