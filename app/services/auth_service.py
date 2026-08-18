from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.medical_staff import MedicalStaff
from app.schemas.medical import StaffLoginRequest, StaffRegisterRequest


def register_staff(db: Session, data: StaffRegisterRequest) -> MedicalStaff:
    existing = db.query(MedicalStaff).filter(MedicalStaff.username == data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username đã tồn tại",
        )

    staff = MedicalStaff(
        username=data.username,
        hashed_password=hash_password(data.password),
        role=data.role,
    )
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


def authenticate_staff(db: Session, data: StaffLoginRequest) -> tuple[str, int]:
    invalid_credentials = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Thông tin đăng nhập không chính xác",
    )

    staff = db.query(MedicalStaff).filter(MedicalStaff.username == data.username).first()

    # Message chung chung dù sai username hay sai password (chống dò tài khoản)
    if not staff or not verify_password(data.password, staff.hashed_password):
        raise invalid_credentials

    return create_access_token(subject=staff.username, role=staff.role.value)
