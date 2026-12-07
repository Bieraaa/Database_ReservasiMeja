from datetime import datetime
from pydantic import BaseModel, Field
from pydantic import model_validator

class ReservasiRequest(BaseModel):
    idCustomer: int = Field(gt=0)
    waktu_mulai: datetime
    waktu_selesai: datetime
    jumlah_orang: int = Field(gt=0)

    @model_validator(mode="after")
    def validasi_waktu(self):
        if self.waktu_selesai <= self.waktu_mulai:
            raise ValueError(
                "Waktu selesai harus setelah waktu mulai"
            )
        return self


class UpdateStatusReservasiRequest(BaseModel):
    statusBaru: str = Field(
        min_length=1,
        max_length=20
    )


class LihatDaftarMejaRequest(BaseModel):
    waktu_mulai: datetime
    waktu_selesai: datetime
    jumlah_orang: int = Field(gt=0)

    @model_validator(mode="after")
    def validasi_waktu(self):
        if self.waktu_selesai <= self.waktu_mulai:
            raise ValueError(
                "Waktu selesai harus setelah waktu mulai"
            )
        return self
