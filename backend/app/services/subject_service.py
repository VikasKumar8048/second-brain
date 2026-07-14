# ==========================================================================
# app/services/subject_service.py
# --------------------------------------------------------------------------
# WHY OWNERSHIP CHECKS LIVE HERE (not in the repository):
#   "Can this user modify this subject?" is a BUSINESS/AUTHORIZATION rule,
#   not a data-access detail. The repository just fetches rows; the
#   service decides whether the current user is allowed to act on them.
#   This is what `_get_owned_subject_or_404` does below — every
#   update/delete goes through it.
# ==========================================================================

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.subject import Subject
from app.repositories.subject_repository import SubjectRepository
from app.schemas.subject import SubjectCreate, SubjectUpdate, SubjectWithStats


class SubjectService:
    def __init__(self, db: Session):
        self.db = db
        self.subject_repo = SubjectRepository(db)

    def create_subject(self, owner_id: int, data: SubjectCreate) -> Subject:
        subject = Subject(
            name=data.name,
            description=data.description,
            color=data.color,
            owner_id=owner_id,
        )
        return self.subject_repo.create(subject)

    def list_subjects(self, owner_id: int, skip: int = 0, limit: int = 20) -> list[Subject]:
        return self.subject_repo.list_by_owner(owner_id, skip, limit)

    def list_subjects_with_stats(self, owner_id: int) -> list[SubjectWithStats]:
        """Used by the dashboard — attaches note counts to each subject."""
        subjects = self.subject_repo.list_by_owner(owner_id, skip=0, limit=100)
        result = []
        for subject in subjects:
            notes_count = self.subject_repo.notes_count_for_subject(subject.id)
            result.append(
                SubjectWithStats(
                    **{
                        "id": subject.id,
                        "name": subject.name,
                        "description": subject.description,
                        "color": subject.color,
                        "owner_id": subject.owner_id,
                        "created_at": subject.created_at,
                        "updated_at": subject.updated_at,
                        "notes_count": notes_count,
                        "tasks_count": 0,  # tasks aren't tied 1:1 to subjects; left for future use
                    }
                )
            )
        return result

    def get_subject(self, owner_id: int, subject_id: int) -> Subject:
        return self._get_owned_subject_or_404(owner_id, subject_id)

    def update_subject(self, owner_id: int, subject_id: int, data: SubjectUpdate) -> Subject:
        subject = self._get_owned_subject_or_404(owner_id, subject_id)

        # `exclude_unset=True`: only fields the client actually sent are
        # applied — this gives us proper PATCH (partial update) semantics
        # instead of overwriting untouched fields with None.
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(subject, field, value)

        return self.subject_repo.update(subject)

    def delete_subject(self, owner_id: int, subject_id: int) -> None:
        subject = self._get_owned_subject_or_404(owner_id, subject_id)
        self.subject_repo.soft_delete(subject)

    def _get_owned_subject_or_404(self, owner_id: int, subject_id: int) -> Subject:
        subject = self.subject_repo.get_by_id(subject_id)
        if not subject:
            raise NotFoundException("Subject not found.")
        if subject.owner_id != owner_id:
            # 403, not 404: we deliberately distinguish "doesn't exist" from
            # "exists but isn't yours" at the exception level (see error_handlers.py
            # for how each maps to an HTTP status).
            raise ForbiddenException("You don't have access to this subject.")
        return subject
