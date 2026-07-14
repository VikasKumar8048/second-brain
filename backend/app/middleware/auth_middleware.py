# ==========================================================================
# app/middleware/auth_middleware.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Provides `get_current_user`, a FastAPI dependency that every protected
#   route uses to (a) require a valid JWT and (b) inject the authenticated
#   User object into the route function.
#
# WHY OAuth2PasswordBearer:
#   This is FastAPI's built-in helper for the standard "Bearer token"
#   auth flow. It also auto-generates the "Authorize" button in the
#   /docs Swagger UI, so you can test protected endpoints interactively.
#
# HOW THIS CONNECTS:
#   Any router does:
#     `current_user: User = Depends(get_current_user)`
#   FastAPI resolves the dependency chain: extract token from Authorization
#   header -> decode JWT -> look up user in DB -> inject into route.
# ==========================================================================

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedException
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository

# tokenUrl points to the login endpoint — used only for Swagger UI docs,
# it doesn't affect actual token validation logic below.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if payload is None:
        raise UnauthorizedException("Could not validate credentials.")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("Could not validate credentials.")

    user_repo = UserRepository(db)
    user = user_repo.get_by_id(int(user_id))
    if user is None:
        raise UnauthorizedException("User no longer exists.")

    return user
