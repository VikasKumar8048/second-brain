# ==========================================================================
# app/repositories/base_repository.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The REPOSITORY PATTERN separates "how do I talk to the database" from
#   "what are the business rules". Repositories know SQLAlchemy queries.
#   They know NOTHING about HTTP, JWT, or business rules like "a user can
#   only see their own notes" (that check lives in the service layer).
#
# WHY A GENERIC BASE CLASS:
#   Note/Subject/Task/PDFDocument repositories all need the same basic
#   operations (get by id, list, create, soft-delete). Writing this once
#   with generics avoids copy-pasting the same 5 methods into 4 files.
#
# HOW THIS CONNECTS:
#   `class NoteRepository(BaseRepository[Note]): ...` inherits get/create/etc.
#   for free, and adds Note-specific queries (like search_by_title) on top.
# ==========================================================================

from typing import Generic, TypeVar

from sqlalchemy.orm import Session

from app.database.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: type[ModelType], db: Session):
        self.model = model
        self.db = db

    def get_by_id(self, id: int) -> ModelType | None:
        """Fetch a single row by primary key, excluding soft-deleted rows."""
        return (
            self.db.query(self.model)
            .filter(self.model.id == id, self.model.is_deleted == False)  # noqa: E712
            .first()
        )

    def list_all(self, skip: int = 0, limit: int = 20) -> list[ModelType]:
        """Basic pagination-ready listing (skip/limit = OFFSET/LIMIT in SQL)."""
        return (
            self.db.query(self.model)
            .filter(self.model.is_deleted == False)  # noqa: E712
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)  # populates DB-generated fields like id, created_at
        return obj

    def update(self, obj: ModelType) -> ModelType:
        """
        Caller mutates the object's attributes, then passes it here to persist.
        We don't do `db.merge()` because the object is already tracked by
        the session (it was fetched via get_by_id in the same request).
        """
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def soft_delete(self, obj: ModelType) -> None:
        """
        Sets is_deleted=True instead of actually removing the row.
        See app/models/base.py for the full rationale on soft deletes.
        """
        obj.is_deleted = True
        self.db.commit()
