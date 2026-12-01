from pydantic import BaseModel, Field
from typing import Optional


class MenuResponse(BaseModel):
    idMenu: int = Field(alias="idmenu")
    namaMenu: str = Field(alias="namamenu")
    harga: int
    deskripsi: Optional[str] = None

    class Config:
        populate_by_name = True

class MenuRequest(BaseModel):
    namaMenu: str = Field(max_lenght = 20)
    harga: int
    deskripsi: str = Field(max_length=255)