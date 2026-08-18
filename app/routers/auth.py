from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.medical import (
    StaffLoginRequest,
    StaffRegisterRequest,
    StaffRegisterResponse,
    TokenResponse,
)
from app.services.auth_service import authenticate_staff, register_staff

router = APIRouter(prefix="/api/v1/medical", tags=["medical-auth"])


@router.post("/register", response_model=StaffRegisterResponse, status_code=201)
def register(data: StaffRegisterRequest, db: Session = Depends(get_db)):
    staff = register_staff(db, data)
    return staff


@router.post("/login", response_model=TokenResponse)
def login(data: StaffLoginRequest, db: Session = Depends(get_db)):
    access_token, expires_in = authenticate_staff(db, data)
    return TokenResponse(access_token=access_token, expires_in=expires_in)
