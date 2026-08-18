from pydantic import BaseModel, Field

from app.models.medical_staff import UserRole


class StaffRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)
    role: UserRole


class StaffLoginRequest(BaseModel):
    username: str
    password: str


class StaffRegisterResponse(BaseModel):
    id: int
    username: str
    role: UserRole

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class PrescriptionCreateRequest(BaseModel):
    patient_name: str = Field(min_length=1, max_length=100)
    medication: str = Field(min_length=1, max_length=200)
    dosage: str = Field(min_length=1, max_length=100)


class PrescriptionResponse(BaseModel):
    message: str
    prescribed_by: str
    patient_name: str
    medication: str
    dosage: str


class PrescriptionListResponse(BaseModel):
    message: str
    viewed_by: str
    role: UserRole
