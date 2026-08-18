from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings


# ---------- Password hashing (bcrypt with random salt) ----------
# Module độc lập, không phụ thuộc FastAPI/DB - chỉ lo băm & so khớp mật khẩu.

def hash_password(plain_password: str) -> str:
    """Sinh salt ngẫu nhiên và hash mật khẩu. bcrypt giới hạn input 72 byte."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except ValueError:
        return False


# ---------- JWT (HS256) với role-based claim ----------
# Module độc lập xử lý tạo/giải mã JWT.

def create_access_token(subject: str, role: str) -> tuple[str, int]:
    now = datetime.now(timezone.utc)
    expire_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = now + expire_delta

    payload = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }

    token = jwt.encode(payload, settings.MEDCARE_SECRET_KEY, algorithm=settings.ALGORITHM)
    return token, int(expire_delta.total_seconds())


def decode_access_token(token: str) -> dict:
    """Raise jwt.PyJWTError (ExpiredSignatureError, InvalidTokenError, ...) nếu token sai/hết hạn."""
    return jwt.decode(token, settings.MEDCARE_SECRET_KEY, algorithms=[settings.ALGORITHM])
