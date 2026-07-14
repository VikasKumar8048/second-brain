# ==========================================================================
# app/schemas/task.py
# --------------------------------------------------------------------------
# WHY WE IMPORT ENUMS FROM app.models.task:
#   The TaskPriority/TaskStatus enums are the SAME on the DB side and the
#   API side — a task's priority can only ever be "low/medium/high"
#   whether you're looking at the database row or the JSON response.
#   Reusing one enum definition (instead of redefining it in schemas)
#   avoids the two drifting out of sync.
# ==========================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.task import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.TODO
    due_date: datetime | None = None
    subject_id: int | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None
    subject_id: int | None = None


class TaskResponse(TaskBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
