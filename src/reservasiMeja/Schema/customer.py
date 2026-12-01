from pydantic import BaseModel, Field, EmailStr

class CustomerRequest(BaseModel):
    nama: str = Field(
        min_length=1,
        max_length=255
    )

    nomor_telepon: str = Field(
        min_length=1,
        max_length=255
    )

    email: str = Field(
        min_length=1,
        max_length=255
    )

class CustomerRequest(BaseModel):
    nama: str = Field(min_length=1, max_length=255)
    nomor_telepon: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=1, max_length=255)