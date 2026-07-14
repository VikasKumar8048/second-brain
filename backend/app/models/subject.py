# ==========================================================================
# app/models/subject.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   A "Subject" is the top-level organizing unit of knowledge (e.g. "DSA",
#   "System Design", "Backend Engineering"). Notes and PDFs belong to a
#   Subject — this creates the "Knowledge Collections" hierarchy.
#
# HOW THIS CONNECTS:
#   - Foreign key `owner_id` -> users.id ties every subject to its creator.
#   - `notes` relationship lets us fetch all notes for a subject in one query.
# ==========================================================================

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.base import TimestampMixin


class Subject(Base, TimestampMixin):
    __tablename__ = "subjects"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Optional color/icon tag for the frontend UI (e.g. "#3b82f6").
    # Nullable because it's cosmetic, not core data.
    color: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # ForeignKey + index=True: nearly every query here is
    # "get subjects WHERE owner_id = current_user.id"
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # --- Relationships ---
    owner: Mapped["User"] = relationship(back_populates="subjects")
    notes: Mapped[list["Note"]] = relationship(back_populates="subject")
    pdf_documents: Mapped[list["PDFDocument"]] = relationship(back_populates="subject")

    def __repr__(self) -> str:
        return f"<Subject id={self.id} name={self.name}>"
