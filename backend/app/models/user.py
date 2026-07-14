# ==========================================================================
# app/models/user.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Defines the `users` table — the root of almost every relationship in
#   this app (a Subject/Note/Task/PDF all belong to a User).
#
# HOW THIS CONNECTS:
#   - `relationship()` fields below let us do `user.subjects`, `user.notes`
#     etc. in Python without writing manual JOINs everywhere.
#   - `back_populates` links both sides of the relationship (e.g. User.subjects
#     <-> Subject.owner) so SQLAlchemy keeps them in sync in memory.
#   - `cascade="all, delete-orphan"` is deliberately NOT used here because
#     we soft-delete (see models/base.py) rather than hard-delete children.
# ==========================================================================

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.base import TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    # unique=True + index=True: every login/registration check queries by
    # email, so we index it. unique=True enforces one account per email
    # at the DATABASE level (never trust only application-level checks).
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Never store plaintext passwords — only the bcrypt hash (see core/security.py)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # --- Relationships (one User has many of each) ---
    subjects: Mapped[list["Subject"]] = relationship(back_populates="owner")
    notes: Mapped[list["Note"]] = relationship(back_populates="owner")
    tasks: Mapped[list["Task"]] = relationship(back_populates="owner")
    pdf_documents: Mapped[list["PDFDocument"]] = relationship(back_populates="owner")

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email}>"
