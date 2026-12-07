from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class MenuResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    idMenu: int = Field(alias="idmenu")
    namaMenu: str = Field(alias="namamenu")
    harga: int
    deskripsi: Optional[str] = None


class MenuRequest(BaseModel):
    namaMenu: str = Field(min_length=1, max_length=20)
    harga: int = Field(gt=0)
    deskripsi: str = Field(max_length=255)


class UpdateMenuRequest(BaseModel):
    namaMenu: str = Field(min_length=1, max_length=20)
    harga: int = Field(gt=0)
    deskripsi: str = Field(max_length=255)