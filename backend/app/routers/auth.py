# ==========================================================================
# app/routers/auth.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Defines the HTTP surface for authentication: register, login, and
#   "who am I" (used by the frontend to check if a stored token is valid
#   on page load).
#
# WHY ROUTERS STAY THIN:
#   Notice each function here is ~3 lines of actual logic: parse input
#   (FastAPI + Pydantic do this automatically), call the service, return
#   the result. All the real logic (duplicate email checks, password
#   hashing, JWT creation) lives in AuthService. This makes routers easy
#   to read and the business logic easy to unit test independently.
# ==========================================================================

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Create a new user account."""
    service = AuthService(db)
    user = service.register(user_data)
    return user


@router.post("/login", response_model=Token)
def login(
    # OAuth2PasswordRequestForm expects form fields `username` and `password`
    # (not JSON) — this is the FastAPI-recommended, OpenAPI-standard way to
    # do login, and it's what makes the Swagger UI "Authorize" button work.
    # We treat the `username` field as the user's email.
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Authenticate and receive a JWT access token."""
    service = AuthService(db)
    access_token = service.authenticate(email=form_data.username, password=form_data.password)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user — used by the frontend on app load."""
    return current_user
