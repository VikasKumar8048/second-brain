# ==========================================================================
# app/models/note.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The core "Smart Notes" entity. A note always belongs to a Subject and
#   a User. Content is stored as plain text for now (rich text is just
#   markdown/HTML string at the DB level — the "richness" is a frontend
#   rendering concern, not a schema concern).
#
# WHY THIS ARCHITECTURE (future-proofing):
#   We deliberately DON'T add embedding/vector columns yet, per the
#   "don't over-engineer now" requirement. But because `content` is a
#   plain Text column, adding a `pgvector` embedding column later
#   (for semantic search / RAG) is a simple additive migration —
#   it won't require restructuring this table.
# ==========================================================================

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.base import TimestampMixin


class Note(Base, TimestampMixin):
    __tablename__ = "notes"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")

    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), nullable=False, index=True)

    # --- Relationships ---
    owner: Mapped["User"] = relationship(back_populates="notes")
    subject: Mapped["Subject"] = relationship(back_populates="notes")

    # Composite index: our most common query is
    # "get this user's notes for this subject" — indexing both columns
    # together makes that lookup fast without scanning irrelevant rows.
    __table_args__ = (
        Index("ix_notes_owner_subject", "owner_id", "subject_id"),
    )

    def __repr__(self) -> str:
        return f"<Note id={self.id} title={self.title!r}>"
