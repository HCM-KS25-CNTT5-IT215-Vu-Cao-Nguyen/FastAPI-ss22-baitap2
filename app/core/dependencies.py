from dataclasses import dataclass

import jwt
from fastapi import Depends, Header, HTTPException, status

from app.core.security import decode_access_token
from app.models.medical_staff import UserRole


@dataclass
class CurrentStaff:
    username: str
    role: UserRole


def get_current_staff(authorization: str | None = Header(default=None)) -> CurrentStaff:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token không hợp lệ hoặc đã hết hạn",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not authorization or not authorization.startswith("Bearer "):
        raise credentials_error

    token = authorization.removeprefix("Bearer ").strip()

    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise credentials_error
    except jwt.InvalidTokenError:
        raise credentials_error

    username = payload.get("sub")
    role = payload.get("role")
    if not username or role not in (UserRole.DOCTOR.value, UserRole.PHARMACIST.value):
        raise credentials_error

    return CurrentStaff(username=username, role=UserRole(role))


def require_doctor(staff: CurrentStaff = Depends(get_current_staff)) -> CurrentStaff:
    """Chỉ cho phép role == doctor. Pharmacist gọi vào sẽ bị 403 Forbidden."""
    if staff.role != UserRole.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không đủ quyền hạn: chỉ Doctor được phép thực hiện thao tác này",
        )
    return staff
