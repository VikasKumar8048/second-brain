# ==========================================================================
# app/services/dashboard_service.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The dashboard aggregates data from Subject, Note, and Task repositories
#   into one response. This orchestration logic belongs in a service, not
#   scattered across the router — routers should stay thin.
# ==========================================================================

from sqlalchemy.orm import Session

from app.models.task import TaskStatus
from app.repositories.note_repository import NoteRepository
from app.repositories.subject_repository import SubjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.dashboard import DashboardResponse
from app.schemas.note import NoteResponse
from app.schemas.task import TaskResponse
from app.services.subject_service import SubjectService


class DashboardService:
    def __init__(self, db: Session):
        self.db = db
        self.subject_repo = SubjectRepository(db)
        self.note_repo = NoteRepository(db)
        self.task_repo = TaskRepository(db)
        self.subject_service = SubjectService(db)

    def get_dashboard(self, owner_id: int) -> DashboardResponse:
        total_subjects = self.subject_repo.count_by_owner(owner_id)
        total_notes = self.note_repo.count_by_owner(owner_id)
        total_tasks = self.task_repo.count_by_owner(owner_id)
        pending_tasks = self.task_repo.count_by_owner(owner_id, status=TaskStatus.TODO)

        recent_notes = self.note_repo.recent_by_owner(owner_id, limit=5)
        recent_tasks = self.task_repo.recent_by_owner(owner_id, limit=5)
        subjects_with_stats = self.subject_service.list_subjects_with_stats(owner_id)

        return DashboardResponse(
            total_subjects=total_subjects,
            total_notes=total_notes,
            total_tasks=total_tasks,
            pending_tasks=pending_tasks,
            recent_notes=[NoteResponse.model_validate(n) for n in recent_notes],
            recent_tasks=[TaskResponse.model_validate(t) for t in recent_tasks],
            subjects=subjects_with_stats,
        )
