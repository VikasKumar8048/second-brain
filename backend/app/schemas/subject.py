# ==========================================================================
# app/schemas/subject.py
# --------------------------------------------------------------------------
# See app/schemas/user.py for the general Base/Create/Update/Response
# pattern explanation. This file follows the same convention.
# ==========================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SubjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    description: str | None = None
    color: str | None = Field(None, max_length=20)


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    """All fields optional — client sends only what changed (PATCH semantics)."""
    name: str | None = Field(None, min_length=1, max_length=150)
    description: str | None = None
    color: str | None = Field(None, max_length=20)


class SubjectResponse(SubjectBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SubjectWithStats(SubjectResponse):
    """
    Extended response used on the Dashboard, where we also want counts
    without the client having to make separate requests per subject.
    """
    notes_count: int = 0
    tasks_count: int = 0
