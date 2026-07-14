# ==========================================================================
# app/models/task.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Represents to-do items with priority/status/due dates — a lightweight
#   task manager tied to the knowledge base (e.g. "Revise Chapter 3").
#
# WHY ENUMS FOR priority/status:
#   Using Python Enums (mapped to SQL native ENUM types) instead of raw
#   strings gives us:
#     - Database-level validation (Postgres rejects invalid values)
#     - No typos like "hihg" vs "high" silently corrupting data
#     - Self-documenting code (Pydantic schemas reuse the same enum)
# ==========================================================================

import enum
from datetime import datetime

from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.base import TimestampMixin


class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskStatus(str, enum.Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Task(Base, TimestampMixin):
    __tablename__ = "tasks"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    priority: Mapped[TaskPriority] = mapped_column(
        SAEnum(TaskPriority, name="task_priority_enum"),
        default=TaskPriority.MEDIUM,
        nullable=False,
    )
    status: Mapped[TaskStatus] = mapped_column(
        SAEnum(TaskStatus, name="task_status_enum"),
        default=TaskStatus.TODO,
        nullable=False,
        index=True,  # dashboards filter "tasks WHERE status = todo" often
    )

    due_date: Mapped[datetime | None] = mapped_column(nullable=True)

    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Optional link to a Subject (a task can exist standalone or tied to a subject)
    subject_id: Mapped[int | None] = mapped_column(
        ForeignKey("subjects.id"), nullable=True, index=True
    )

    # --- Relationships ---
    owner: Mapped["User"] = relationship(back_populates="tasks")

    def __repr__(self) -> str:
        return f"<Task id={self.id} title={self.title!r} status={self.status}>"
