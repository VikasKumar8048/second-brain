# ==========================================================================
# app/services/note_service.py
# --------------------------------------------------------------------------
# Follows the same Router -> Service -> Repository pattern as SubjectService.
# See that file's header comment for the full rationale.
# ==========================================================================

import math

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.note import Note
from app.repositories.note_repository import NoteRepository
from app.repositories.subject_repository import SubjectRepository
from app.schemas.note import NoteCreate, NoteUpdate, PaginatedNotesResponse, NoteResponse


class NoteService:
    def __init__(self, db: Session):
        self.db = db
        self.note_repo = NoteRepository(db)
        self.subject_repo = SubjectRepository(db)

    def create_note(self, owner_id: int, data: NoteCreate) -> Note:
        # Business rule: a note must belong to a subject the user actually owns.
        # Without this check, a user could attach notes to someone else's subject.
        subject = self.subject_repo.get_by_id(data.subject_id)
        if not subject or subject.owner_id != owner_id:
            raise NotFoundException("Subject not found.")

        note = Note(
            title=data.title,
            content=data.content,
            owner_id=owner_id,
            subject_id=data.subject_id,
        )
        return self.note_repo.create(note)

    def list_notes(
        self, owner_id: int, subject_id: int | None, page: int, page_size: int
    ) -> PaginatedNotesResponse:
        skip = (page - 1) * page_size
        items = self.note_repo.list_by_owner(owner_id, subject_id, skip, page_size)
        total = self.note_repo.count_by_owner(owner_id, subject_id)

        return PaginatedNotesResponse(
            items=[NoteResponse.model_validate(n) for n in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if total else 0,
        )

    def search_notes(self, owner_id: int, query: str, page: int, page_size: int) -> list[Note]:
        skip = (page - 1) * page_size
        return self.note_repo.search_notes(owner_id, query, skip, page_size)

    def get_note(self, owner_id: int, note_id: int) -> Note:
        return self._get_owned_note_or_404(owner_id, note_id)

    def update_note(self, owner_id: int, note_id: int, data: NoteUpdate) -> Note:
        note = self._get_owned_note_or_404(owner_id, note_id)

        # If subject_id is being changed, validate the NEW subject is also owned.
        update_data = data.model_dump(exclude_unset=True)
        if "subject_id" in update_data:
            subject = self.subject_repo.get_by_id(update_data["subject_id"])
            if not subject or subject.owner_id != owner_id:
                raise NotFoundException("Subject not found.")

        for field, value in update_data.items():
            setattr(note, field, value)

        return self.note_repo.update(note)

    def delete_note(self, owner_id: int, note_id: int) -> None:
        note = self._get_owned_note_or_404(owner_id, note_id)
        self.note_repo.soft_delete(note)

    def _get_owned_note_or_404(self, owner_id: int, note_id: int) -> Note:
        note = self.note_repo.get_by_id(note_id)
        if not note:
            raise NotFoundException("Note not found.")
        if note.owner_id != owner_id:
            raise ForbiddenException("You don't have access to this note.")
        return note
