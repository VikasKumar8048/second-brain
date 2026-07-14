# ==========================================================================
# app/schemas/note.py
# --------------------------------------------------------------------------
# WHY THE PaginatedNotesResponse SCHEMA:
#   Returning a bare list `[Note, Note, ...]` from an API works for small
#   datasets but breaks down in production — you need to tell the client
#   the total count, current page, etc. so it can render pagination UI.
#   We define this shape now on the Notes endpoint (our most data-heavy
#   list) as the template other list endpoints (tasks, subjects) can copy.
# ==========================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NoteBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = ""


class NoteCreate(NoteBase):
    subject_id: int


class NoteUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    content: str | None = None
    subject_id: int | None = None


class NoteResponse(NoteBase):
    id: int
    owner_id: int
    subject_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedNotesResponse(BaseModel):
    items: list[NoteResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
