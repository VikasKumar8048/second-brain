# ==========================================================================
# app/schemas/user.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Pydantic schemas are DIFFERENT from SQLAlchemy models. Models describe
#   DATABASE tables. Schemas describe API request/response SHAPES. Mixing
#   them is a common beginner mistake — e.g. you never want to accidentally
#   return `hashed_password` in an API response, which is trivial to avoid
#   by simply not including that field in the response schema.
#
# WHY MULTIPLE SCHEMAS PER ENTITY (Base/Create/Update/Response pattern):
#   - Base: shared fields
#   - Create: what the CLIENT sends to create a resource (may include password)
#   - Update: what the CLIENT sends to update (all fields optional)
#   - Response (a.k.a. "Read" or "Out"): what the SERVER sends back
#     (never includes password, includes DB-generated fields like id)
#   This separation is the standard FastAPI production pattern.
# ==========================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)


class UserCreate(UserBase):
    # Only present on registration — never stored or returned as plaintext.
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime

    # model_config with from_attributes=True (Pydantic v2 syntax) allows
    # this schema to be built directly from a SQLAlchemy model instance,
    # e.g. `UserResponse.model_validate(user_orm_object)`.
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Shape returned by the /login endpoint."""
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Shape of the decoded JWT payload — used internally, not exposed via API."""
    sub: str | None = None
