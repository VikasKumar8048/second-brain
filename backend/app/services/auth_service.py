# ==========================================================================
# app/services/auth_service.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The SERVICE LAYER holds business logic — rules that aren't specific to
#   HTTP or to raw SQL. "A user can't register with an email that's already
#   taken" is a business rule. It belongs here, not in the router (HTTP
#   concern) and not in the repository (pure data access).
#
# WHY THIS ARCHITECTURE (Router -> Service -> Repository):
#   - Router: parses HTTP request, calls service, returns HTTP response
#   - Service: enforces business rules, orchestrates repositories, raises
#     domain exceptions
#   - Repository: talks to the database
#   This layering means you can unit-test AuthService with a fake/mock
#   repository, with zero FastAPI or HTTP involved.
# ==========================================================================

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, user_data: UserCreate) -> User:
        # Business rule: one account per email address.
        existing_user = self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise ConflictException("An account with this email already exists.")

        new_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            hashed_password=hash_password(user_data.password),
        )
        return self.user_repo.create(new_user)

    def authenticate(self, email: str, password: str) -> str:
        """
        Verifies credentials and returns a signed JWT access token.
        Deliberately raises the SAME error message for "no such user" and
        "wrong password" — revealing which one it was lets attackers
        enumerate valid emails. This is a standard security practice.
        """
        user = self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Incorrect email or password.")

        access_token = create_access_token(data={"sub": str(user.id)})
        return access_token
