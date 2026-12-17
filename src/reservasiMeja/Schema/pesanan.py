from pydantic import BaseModel, Field
from typing import List


class DetailPesananRequest(BaseModel):
    idMenu: int = Field(gt=0)
    kuantitas: int = Field(gt=0)


class PesananRequest(BaseModel):
    idReservasi: int = Field(gt=0)
    detail: List[DetailPesananRequest] = Field(min_length=1)