
from datetime import datetime
from pydantic import BaseModel, Field

class ReservasiRequest(BaseModel):
    idCustomer: int = Field(gt=0)
    waktu_mulai: datetime
    waktu_selesai: datetime
    jumlah_orang: int = Field(gt=0)

