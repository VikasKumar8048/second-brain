# ==========================================================================
# app/routers/notes.py
# --------------------------------------------------------------------------
# WHY /notes/search IS ITS OWN ROUTE (not a query param on GET /notes):
#   It's declared BEFORE `/{note_id}` intentionally. FastAPI matches routes
#   in the order they're registered — if `/{note_id}` were declared first,
#   a request to `/notes/search` would incorrectly match it, trying to
#   parse "search" as an integer note_id and failing with a 422 error.
#   This is a common FastAPI gotcha worth knowing.
# ==========================================================================

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.note import (
    NoteCreate,
    NoteResponse,
    NoteUpdate,
    PaginatedNotesResponse,
)
from app.services.note_service import NoteService
from app.utils.pagination import PaginationParams, pagination_params

router = APIRouter(prefix="/api/v1/notes", tags=["Notes"])


@router.post("", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note(
    data: NoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = NoteService(db)
    return service.create_note(current_user.id, data)


@router.get("", response_model=PaginatedNotesResponse)
def list_notes(
    subject_id: int | None = Query(None, description="Filter notes by subject"),
    pagination: PaginationParams = Depends(pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = NoteService(db)
    return service.list_notes(current_user.id, subject_id, pagination.page, pagination.page_size)


@router.get("/search", response_model=list[NoteResponse])
def search_notes(
    q: str = Query(..., min_length=1, description="Search term"),
    pagination: PaginationParams = Depends(pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Simple ILIKE-based keyword search across title/content.
    NOTE for future-you: this is the endpoint you'll upgrade to semantic
    search once pgvector + embeddings are added — same URL, smarter backend.
    """
    service = NoteService(db)
    return service.search_notes(current_user.id, q, pagination.page, pagination.page_size)


@router.get("/{note_id}", response_model=NoteResponse)
def get_note(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = NoteService(db)
    return service.get_note(current_user.id, note_id)


@router.put("/{note_id}", response_model=NoteResponse)
def update_note(
    note_id: int,
    data: NoteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = NoteService(db)
    return service.update_note(current_user.id, note_id, data)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = NoteService(db)
    service.delete_note(current_user.id, note_id)
