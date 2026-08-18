from fastapi import FastAPI

from app.database import Base, engine
from app.models import medical_staff  # noqa: F401 (đảm bảo model được đăng ký trước create_all)
from app.routers import auth, prescriptions

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MedCare Auth Service",
    description="Xác thực stateless JWT có phân quyền (doctor/pharmacist) cho hệ thống đơn thuốc điện tử MedCare.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(prescriptions.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "medcare-auth"}
