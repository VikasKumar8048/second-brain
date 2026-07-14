# ==========================================================================
# app/repositories/task_repository.py
# --------------------------------------------------------------------------
# WHY status/priority ARE OPTIONAL FILTER PARAMS:
#   This mirrors real production APIs — e.g. a Kanban board frontend needs
#   `GET /tasks?status=todo` or `GET /tasks?priority=high` without needing
#   separate endpoints for every combination.
# ==========================================================================

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.repositories.base_repository import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, db: Session):
        super().__init__(Task, db)

    def list_by_owner(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Task]:
        query = self.db.query(Task).filter(
            Task.owner_id == owner_id, Task.is_deleted == False  # noqa: E712
        )
        if status is not None:
            query = query.filter(Task.status == status)
        return query.order_by(Task.due_date.asc().nullslast()).offset(skip).limit(limit).all()

    def count_by_owner(self, owner_id: int, status: TaskStatus | None = None) -> int:
        query = self.db.query(func.count(Task.id)).filter(
            Task.owner_id == owner_id, Task.is_deleted == False  # noqa: E712
        )
        if status is not None:
            query = query.filter(Task.status == status)
        return query.scalar()

    def recent_by_owner(self, owner_id: int, limit: int = 5) -> list[Task]:
        """Used by the dashboard's 'recent tasks' widget."""
        return (
            self.db.query(Task)
            .filter(Task.owner_id == owner_id, Task.is_deleted == False)  # noqa: E712
            .order_by(Task.created_at.desc())
            .limit(limit)
            .all()
        )
