# ==========================================================================
# app/repositories/subject_repository.py
# --------------------------------------------------------------------------
# WHY OWNER-SCOPED QUERIES:
#   Almost every query here filters `owner_id == user_id`. This enforces
#   data isolation at the query level — combined with the service-layer
#   ownership checks, this gives defense-in-depth against one user ever
#   seeing another user's data.
# ==========================================================================

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.note import Note
from app.models.subject import Subject
from app.repositories.base_repository import BaseRepository


class SubjectRepository(BaseRepository[Subject]):
    def __init__(self, db: Session):
        super().__init__(Subject, db)

    def list_by_owner(self, owner_id: int, skip: int = 0, limit: int = 20) -> list[Subject]:
        return (
            self.db.query(Subject)
            .filter(Subject.owner_id == owner_id, Subject.is_deleted == False)  # noqa: E712
            .order_by(Subject.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_owner(self, owner_id: int) -> int:
        return (
            self.db.query(func.count(Subject.id))
            .filter(Subject.owner_id == owner_id, Subject.is_deleted == False)  # noqa: E712
            .scalar()
        )

    def notes_count_for_subject(self, subject_id: int) -> int:
        """Used to build the SubjectWithStats response on the dashboard."""
        return (
            self.db.query(func.count(Note.id))
            .filter(Note.subject_id == subject_id, Note.is_deleted == False)  # noqa: E712
            .scalar()
        )
