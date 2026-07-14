# ==========================================================================
# app/repositories/pdf_repository.py
# --------------------------------------------------------------------------
# Straightforward owner-scoped CRUD for PDF metadata records.
# ==========================================================================

from sqlalchemy.orm import Session

from app.models.pdf_document import PDFDocument
from app.repositories.base_repository import BaseRepository


class PDFRepository(BaseRepository[PDFDocument]):
    def __init__(self, db: Session):
        super().__init__(PDFDocument, db)

    def list_by_owner(self, owner_id: int, skip: int = 0, limit: int = 20) -> list[PDFDocument]:
        return (
            self.db.query(PDFDocument)
            .filter(PDFDocument.owner_id == owner_id, PDFDocument.is_deleted == False)  # noqa: E712
            .order_by(PDFDocument.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
