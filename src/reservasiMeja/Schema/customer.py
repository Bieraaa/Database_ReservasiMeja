from pydantic import BaseModel, Field, EmailStr, field_validator


class CustomerRequest(BaseModel):
    nama: str = Field(min_length=1, max_length=255)
    nomor_telepon: str = Field(min_length=1, max_length=255)
    email: EmailStr

    @field_validator("nama", "nomor_telepon", mode="before")
    @classmethod
    def validasi_teks(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Field tidak boleh kosong")
        return value.strip()