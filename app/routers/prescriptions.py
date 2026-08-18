from fastapi import APIRouter, Depends

from app.core.dependencies import CurrentStaff, get_current_staff, require_doctor
from app.schemas.medical import (
    PrescriptionCreateRequest,
    PrescriptionListResponse,
    PrescriptionResponse,
)

router = APIRouter(prefix="/api/v1/prescriptions", tags=["prescriptions"])

# Lưu tạm trong RAM để demo - production nên có bảng Prescription riêng trong DB.
_prescriptions_store: list[dict] = []


@router.post("", response_model=PrescriptionResponse, status_code=201)
def create_prescription(
    data: PrescriptionCreateRequest,
    staff: CurrentStaff = Depends(require_doctor),
):
    """Chỉ role == doctor mới được tạo đơn thuốc. Pharmacist gọi vào -> 403."""
    record = {
        "prescribed_by": staff.username,
        "patient_name": data.patient_name,
        "medication": data.medication,
        "dosage": data.dosage,
    }
    _prescriptions_store.append(record)

    return PrescriptionResponse(
        message="Đơn thuốc đã được tạo thành công",
        **record,
    )


@router.get("/view", response_model=PrescriptionListResponse)
def view_prescriptions(staff: CurrentStaff = Depends(get_current_staff)):
    """Cả doctor và pharmacist đều được xem đơn thuốc để bốc thuốc."""
    return PrescriptionListResponse(
        message=f"Danh sách đơn thuốc hiện có {len(_prescriptions_store)} đơn",
        viewed_by=staff.username,
        role=staff.role,
    )
