# ==========================================================================
# app/repositories/note_repository.py
# --------------------------------------------------------------------------
# WHY search_notes IS SEPARATE FROM list_by_owner:
#   Search needs an ILIKE (case-insensitive LIKE) query with wildcards,
#   which is a fundamentally different SQL shape than a plain listing.
#   Keeping it as its own method keeps each query readable and testable.
#
#   NOTE for future-you: when you add pgvector + embeddings, this is the
#   exact method you'll eventually replace/extend with a semantic search
#   variant (e.g. `semantic_search_notes`) — the router/service call site
#   won't need to change, just which repository method they call.
# ==========================================================================

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.note import Note
from app.repositories.base_repository import BaseRepository


class NoteRepository(BaseRepository[Note]):
    def __init__(self, db: Session):
        super().__init__(Note, db)

    def list_by_owner(
        self,
        owner_id: int,
        subject_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Note]:
        query = self.db.query(Note).filter(
            Note.owner_id == owner_id, Note.is_deleted == False  # noqa: E712
        )
        # Filtering-ready: optional subject_id narrows results without
        # needing a separate endpoint.
        if subject_id is not None:
            query = query.filter(Note.subject_id == subject_id)
        return query.order_by(Note.created_at.desc()).offset(skip).limit(limit).all()

    def count_by_owner(self, owner_id: int, subject_id: int | None = None) -> int:
        query = self.db.query(func.count(Note.id)).filter(
            Note.owner_id == owner_id, Note.is_deleted == False  # noqa: E712
        )
        if subject_id is not None:
            query = query.filter(Note.subject_id == subject_id)
        return query.scalar()

    def search_notes(
        self, owner_id: int, search_term: str, skip: int = 0, limit: int = 20
    ) -> list[Note]:
        """
        Simple keyword search across title + content using ILIKE.
        This is a placeholder for full-text/semantic search later —
        the router's /notes/search endpoint will just start calling a
        different repository method once vector search is added.
        """
        pattern = f"%{search_term}%"
        return (
            self.db.query(Note)
            .filter(
                Note.owner_id == owner_id,
                Note.is_deleted == False,  # noqa: E712
                or_(Note.title.ilike(pattern), Note.content.ilike(pattern)),
            )
            .order_by(Note.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def recent_by_owner(self, owner_id: int, limit: int = 5) -> list[Note]:
        """Used by the dashboard's 'recent notes' widget."""
        return (
            self.db.query(Note)
            .filter(Note.owner_id == owner_id, Note.is_deleted == False)  # noqa: E712
            .order_by(Note.created_at.desc())
            .limit(limit)
            .all()
        )
