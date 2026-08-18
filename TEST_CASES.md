# MedCare Auth - Kịch bản kiểm thử (Test Cases)

Môi trường test: chạy local `uvicorn app.main:app --reload`, dữ liệu SQLite sạch.
Toàn bộ lệnh và kết quả dưới đây được chạy thật (không phải giả lập) trên server đang sống.

---

## Chuẩn bị: đăng ký 2 tài khoản

```bash
curl -X POST http://127.0.0.1:8000/api/v1/medical/register \
  -H "Content-Type: application/json" \
  -d '{"username":"bs_khang","password":"BacSi@2026","role":"doctor"}'
# -> 201 {"id":1,"username":"bs_khang","role":"doctor"}

curl -X POST http://127.0.0.1:8000/api/v1/medical/register \
  -H "Content-Type: application/json" \
  -d '{"username":"ds_lan","password":"DuocSi@2026","role":"pharmacist"}'
# -> 201 {"id":2,"username":"ds_lan","role":"pharmacist"}
```

---

## Test Case 1 — Bác sĩ đăng nhập, lấy token, tạo được đơn thuốc

**Bước 1: Login**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/medical/login \
  -H "Content-Type: application/json" \
  -d '{"username":"bs_khang","password":"BacSi@2026"}'
```
Kết quả: `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJic19raGFuZyIsInJvbGUiOiJkb2N0b3IiLCJpYXQiOjE3ODcwMTQ4MzcsImV4cCI6MTc4NzAxNjAzN30.L_E7ZLE3q4sDaxBxfKPE9SjgzCOR0hHnyNMLpCqpr6w",
  "token_type": "bearer",
  "expires_in": 1200
}
```
(Payload decode được: `sub=bs_khang`, `role=doctor`, `exp - iat = 1200s = 20 phút` ✅)

**Bước 2: Gọi API tạo đơn thuốc bằng token của bác sĩ**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/prescriptions \
  -H "Authorization: Bearer <DOC_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"patient_name":"Nguyen Van A","medication":"Paracetamol","dosage":"500mg x2/ngay"}'
```
Kết quả: **201 Created**
```json
{
  "message": "Đơn thuốc đã được tạo thành công",
  "prescribed_by": "bs_khang",
  "patient_name": "Nguyen Van A",
  "medication": "Paracetamol",
  "dosage": "500mg x2/ngay"
}
```

✅ **PASS** — Bác sĩ đăng nhập, lấy token, tạo đơn thuốc thành công.

---

## Test Case 2 — Dược sĩ: bị chặn tạo đơn (403), nhưng xem đơn được (200)

**Bước 1: Login dược sĩ**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/medical/login \
  -H "Content-Type: application/json" \
  -d '{"username":"ds_lan","password":"DuocSi@2026"}'
```
Kết quả: `200 OK`, nhận `<PH_TOKEN>` với `role=pharmacist`.

**Bước 2a: Dược sĩ thử tạo đơn thuốc (phải bị từ chối)**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/prescriptions \
  -H "Authorization: Bearer <PH_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"patient_name":"Nguyen Van A","medication":"Paracetamol","dosage":"500mg x2/ngay"}'
```
Kết quả: **403 Forbidden**
```json
{"detail": "Không đủ quyền hạn: chỉ Doctor được phép thực hiện thao tác này"}
```

**Bước 2b: Dược sĩ xem đơn thuốc (phải thành công)**
```bash
curl http://127.0.0.1:8000/api/v1/prescriptions/view \
  -H "Authorization: Bearer <PH_TOKEN>"
```
Kết quả: **200 OK**
```json
{"message": "Danh sách đơn thuốc hiện có 1 đơn", "viewed_by": "ds_lan", "role": "pharmacist"}
```

✅ **PASS** — Dược sĩ bị chặn ở endpoint tạo đơn (403) nhưng xem đơn bình thường (200).

---

## Test Case 3 — Token bị giả mạo chữ ký (sửa 1 ký tự) → 401

Lấy token hợp lệ của bác sĩ, sửa ký tự cuối cùng của chữ ký để giả lập giả mạo:

```bash
DOC_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....L_E7ZLE3q4sDaxBxfKPE9SjgzCOR0hHnyNMLpCqpr6w"
TAMPERED="${DOC_TOKEN%?}X"   # đổi ký tự cuối cùng của signature

curl http://127.0.0.1:8000/api/v1/prescriptions/view \
  -H "Authorization: Bearer $TAMPERED"
```
Kết quả: **401 Unauthorized**
```json
{"detail": "Token không hợp lệ hoặc đã hết hạn"}
```

Thử thêm với request không gửi token:
```bash
curl http://127.0.0.1:8000/api/v1/prescriptions/view
```
Kết quả: **401 Unauthorized**
```json
{"detail": "Token không hợp lệ hoặc đã hết hạn"}
```

✅ **PASS** — Chữ ký sai (`jwt.InvalidSignatureError`, một dạng của `InvalidTokenError`) bị PyJWT phát hiện và endpoint trả 401 đúng yêu cầu, áp dụng cho cả 2 route.

---

## Bảng tổng hợp kết quả

| # | Kịch bản | Kỳ vọng | Thực tế |
|---|---|---|---|
| 1 | Doctor login → tạo đơn thuốc | 200 login, 201 create | ✅ 200 / 201 |
| 2a | Pharmacist tạo đơn thuốc | 403 Forbidden | ✅ 403 |
| 2b | Pharmacist xem đơn thuốc | 200 OK | ✅ 200 |
| 3 | Token bị sửa chữ ký | 401 cả 2 route | ✅ 401 / 401 |
| — | Đăng ký role không hợp lệ (vd "nurse") | 422 Validation Error | ✅ 422 |
| — | Login sai mật khẩu | 401, message chung chung | ✅ 401 "Thông tin đăng nhập không chính xác" |

Toàn bộ test được chạy trực tiếp trên server FastAPI (`uvicorn`), log server tương ứng:

```
INFO: "POST /api/v1/medical/register HTTP/1.1" 201 Created
INFO: "POST /api/v1/medical/register HTTP/1.1" 201 Created
INFO: "POST /api/v1/medical/register HTTP/1.1" 422 Unprocessable Entity
INFO: "POST /api/v1/medical/login HTTP/1.1" 200 OK
INFO: "POST /api/v1/medical/login HTTP/1.1" 200 OK
INFO: "POST /api/v1/medical/login HTTP/1.1" 401 Unauthorized
INFO: "POST /api/v1/prescriptions HTTP/1.1" 201 Created
INFO: "POST /api/v1/prescriptions HTTP/1.1" 403 Forbidden
INFO: "GET /api/v1/prescriptions/view HTTP/1.1" 200 OK
INFO: "GET /api/v1/prescriptions/view HTTP/1.1" 200 OK
INFO: "GET /api/v1/prescriptions/view HTTP/1.1" 401 Unauthorized
INFO: "GET /api/v1/prescriptions/view HTTP/1.1" 401 Unauthorized
```
