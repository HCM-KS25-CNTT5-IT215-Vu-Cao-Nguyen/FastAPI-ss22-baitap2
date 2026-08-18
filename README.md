# MedCare Auth Service

Xác thực stateless (JWT, HS256) có phân quyền (Role-based) cho hệ thống đơn thuốc
điện tử MedCare, thay thế Session-Cookie cũ (hay bị Session Hijacking khi bác sĩ
chuyển vùng mạng) và mật khẩu MD5 cũ (dễ bị bẻ bằng Rainbow Table).

## Kiến trúc

```
app/
├── main.py                       # Khởi tạo FastAPI app, mount router
├── config.py                     # Đọc MEDCARE_SECRET_KEY, ... từ .env
├── database.py                   # SQLAlchemy engine/session (SQLite mặc định)
├── models/medical_staff.py       # ORM model MedicalStaff (username, hashed_password, role)
├── schemas/medical.py            # Pydantic v2 schemas (register/login/prescription)
├── core/security.py              # Module độc lập: bcrypt hash/verify + tạo/giải mã JWT
├── core/dependencies.py          # get_current_staff (verify token) + require_doctor (403 nếu không phải doctor)
├── services/auth_service.py      # Business logic: register_staff, authenticate_staff
└── routers/
    ├── auth.py                   # POST /api/v1/medical/register, /login
    └── prescriptions.py          # POST /api/v1/prescriptions (doctor only), GET /view (doctor + pharmacist)
```

Luồng: `router → service → model`. Module bcrypt và module JWT (`app/core/security.py`)
độc lập, không phụ thuộc FastAPI hay DB, đúng yêu cầu "module hóa" của đề bài.

## Cài đặt

```bash
cd medcare-auth
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
pip install -r requirements.txt

cp .env.example .env
```

Mở `.env`, đổi `MEDCARE_SECRET_KEY` thành chuỗi random dài (không commit `.env`):

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

## Chạy server

```bash
uvicorn app.main:app --reload
```

Server: `http://127.0.0.1:8000`, docs: `http://127.0.0.1:8000/docs`.

## Endpoint

| Method | Path | Quyền | Mô tả |
|---|---|---|---|
| POST | `/api/v1/medical/register` | Public | Đăng ký, `role` bắt buộc là `doctor` hoặc `pharmacist` |
| POST | `/api/v1/medical/login` | Public | Đăng nhập, trả JWT (hết hạn sau 20 phút) |
| POST | `/api/v1/prescriptions` | **Chỉ doctor** | Tạo đơn thuốc. Pharmacist gọi → `403` |
| GET | `/api/v1/prescriptions/view` | doctor + pharmacist | Xem đơn thuốc để bốc thuốc |

Xem đầy đủ ví dụ `curl` từng bước kèm response thật ở **`TEST_CASES.md`**.

## Các điểm bảo mật đã xử lý (đúng yêu cầu đề bài)

| Yêu cầu | Cách xử lý |
|---|---|
| Không lưu password thô/MD5 | `bcrypt.hashpw()` với salt ngẫu nhiên (`bcrypt.gensalt()`) — thay thế hoàn toàn MD5 cũ |
| Chống Rainbow Table | Salt ngẫu nhiên mỗi user → cùng password vẫn ra hash khác nhau |
| Stateless — không cần Session/Cookie | Toàn bộ xác thực sau login dùng JWT trong header `Authorization`, không lưu session trên server → bác sĩ chuyển từ Wifi bệnh viện sang 4G không bị văng ra |
| Chống Session Hijacking kiểu cookie cũ | Không dùng cookie phiên; token có `exp` ngắn (20 phút) giảm thời gian khai thác nếu token lộ |
| JWT Header | `alg: HS256` (đối xứng) |
| JWT Payload | `sub` = username, `role` = doctor/pharmacist, `iat`, `exp = iat + 20 phút` |
| JWT Signature | Ký bằng `MEDCARE_SECRET_KEY` đọc từ `.env`, không hardcode |
| Login sai | `401`, message chung chung `"Thông tin đăng nhập không chính xác"` — không lộ sai username hay sai password |
| Phân quyền (RBAC) | `require_doctor` dependency kiểm claim `role` trong JWT, trả `403 Forbidden` nếu pharmacist cố tạo đơn thuốc |
| Token hết hạn / sai chữ ký | PyJWT raise `ExpiredSignatureError` / `InvalidTokenError`, bắt riêng và trả `401` cho cả 2 route |
| SQL Injection | Dùng SQLAlchemy ORM, không nối chuỗi SQL |

## Lưu ý khi mở rộng

- Đơn thuốc hiện lưu tạm trong RAM (`_prescriptions_store` trong `routers/prescriptions.py`)
  để demo nhanh — khi làm thật nên tạo bảng `Prescription` riêng trong DB, liên kết
  `prescribed_by` với `MedicalStaff.id`.
- HS256 dùng chung 1 secret cho ký & xác thực. Nếu hệ thống MedCare có nhiều service
  độc lập cần verify token mà không nên biết secret ký, cân nhắc RS256 (khóa bất đối xứng).
- Muốn thu hồi token trước hạn (bác sĩ bị khóa tài khoản giữa ca trực) thì JWT thuần
  không hỗ trợ — cần thêm cơ chế blacklist token hoặc chuyển sang refresh-token pattern.
