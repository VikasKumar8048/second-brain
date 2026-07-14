# ==========================================================================
# app/models/pdf_document.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Stores METADATA about uploaded PDFs (filename, path, size). We do NOT
#   process PDF content yet — that's intentional per project scope.
#
# WHY THIS ARCHITECTURE (future-proofing for RAG):
#   This table is designed so that when you add AI features later
#   (text extraction, chunking, embeddings), you won't touch this table's
#   existing columns — you'll simply ADD a new related table, e.g.
#   `document_chunks` (chunk_text, embedding vector, pdf_document_id FK).
#   This is why `is_processed` exists now: it's a flag future AI pipeline
#   code will flip to True once embeddings are generated, but for now it
#   just sits at False and is unused. Small, cheap forward-compatibility.
# ==========================================================================

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.base import TimestampMixin


class PDFDocument(Base, TimestampMixin):
    __tablename__ = "pdf_documents"

    # Original filename as uploaded by the user (for display purposes)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)

    # Where the file physically lives on disk (or, later, an S3 key/URL —
    # storage_path is deliberately generic so swapping local disk for S3
    # later means changing the upload SERVICE, not this column).
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)

    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), default="application/pdf")

    # Flag for future AI pipeline (text extraction / embedding generation).
    # Unused today, but having it now avoids a migration later.
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    subject_id: Mapped[int | None] = mapped_column(
        ForeignKey("subjects.id"), nullable=True, index=True
    )

    # --- Relationships ---
    owner: Mapped["User"] = relationship(back_populates="pdf_documents")
    subject: Mapped["Subject"] = relationship(back_populates="pdf_documents")

    def __repr__(self) -> str:
        return f"<PDFDocument id={self.id} filename={self.original_filename!r}>"
