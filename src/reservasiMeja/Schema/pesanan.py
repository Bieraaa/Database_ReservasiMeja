from pydantic import BaseModel, Field
from typing import List, Literal


class DetailPesananRequest(BaseModel):
    idMenu: int = Field(gt=0)
    kuantitas: int = Field(gt=0)


class PesananRequest(BaseModel):
    idReservasi: int = Field(gt=0)
    detail: List[DetailPesananRequest] = Field(min_length=1)

class UpdateStatusPesananRequest(BaseModel):
    statusBaru: Literal["preparing","served", "cancelled"]