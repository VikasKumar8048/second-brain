# ==========================================================================
# app/repositories/user_repository.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   User-specific DB queries that don't fit the generic base repository —
#   most importantly, "find a user by email" (needed for login/registration
#   duplicate checks), which isn't a generic CRUD operation.
# ==========================================================================

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        return (
            self.db.query(User)
            .filter(User.email == email, User.is_deleted == False)  # noqa: E712
            .first()
        )
