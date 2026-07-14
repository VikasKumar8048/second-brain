# ==========================================================================
# app/core/security.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Centralizes ALL security-sensitive logic: password hashing and JWT
#   token creation/verification. Auth bugs are dangerous, so this logic
#   lives in exactly one place instead of being copy-pasted into routers.
#
# WHY THIS APPROACH:
#   - passlib[bcrypt] for hashing: bcrypt is slow-by-design, which is
#     exactly what you want for password hashing (resists brute force).
#     NEVER store plaintext passwords, NEVER use fast hashes like MD5/SHA256
#     for passwords.
#   - python-jose for JWT: industry-standard, well-maintained library for
#     encoding/decoding JSON Web Tokens.
#
# HOW THIS CONNECTS:
#   - app/services/auth_service.py calls hash_password() on register,
#     verify_password() on login, and create_access_token() to issue JWTs.
#   - app/middleware/auth_middleware.py (get_current_user dependency)
#     calls decode_access_token() to validate incoming requests.
# ==========================================================================

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# CryptContext manages hashing algorithm(s). Using bcrypt as the scheme.
# "deprecated=auto" lets passlib auto-upgrade hashes if we ever change schemes.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password before storing it in the database."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash on login."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """
    Create a signed JWT access token.

    `data` is typically {"sub": str(user.id)} — "sub" (subject) is the
    JWT-standard claim for "who this token belongs to".

    We add an "exp" (expiry) claim so tokens auto-invalidate. Short-lived
    tokens are a security best practice — if one leaks, the blast radius
    is limited to ACCESS_TOKEN_EXPIRE_MINUTES.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """
    Decode and verify a JWT. Returns the payload dict if valid,
    or None if the token is invalid/expired/tampered with.

    Returning None (instead of raising here) keeps this function a pure
    utility — the caller (auth middleware) decides how to respond
    (e.g. 401 Unauthorized) which is an HTTP concern, not a security-utils concern.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None
