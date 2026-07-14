# ==========================================================================
# app/schemas/dashboard.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The Dashboard endpoint aggregates data from MULTIPLE tables (subjects,
#   notes, tasks) into one response, so the frontend can render the
#   overview page with a single API call instead of 4-5 separate requests.
#   This schema shape doesn't map to any single DB table — that's fine and
#   expected; not every schema needs a matching model.
# ==========================================================================

from pydantic import BaseModel

from app.schemas.note import NoteResponse
from app.schemas.subject import SubjectWithStats
from app.schemas.task import TaskResponse


class DashboardResponse(BaseModel):
    total_subjects: int
    total_notes: int
    total_tasks: int
    pending_tasks: int

    recent_notes: list[NoteResponse]
    recent_tasks: list[TaskResponse]
    subjects: list[SubjectWithStats]
