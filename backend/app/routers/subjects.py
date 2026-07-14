# ==========================================================================
# app/routers/subjects.py
# --------------------------------------------------------------------------
# Standard CRUD router. `current_user: User = Depends(get_current_user)`
# on every route is what makes these "protected routes" — an invalid or
# missing token causes FastAPI to short-circuit with 401 before the
# function body ever runs.
# ==========================================================================

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.services.subject_service import SubjectService
from app.utils.pagination import PaginationParams, pagination_params

router = APIRouter(prefix="/api/v1/subjects", tags=["Subjects"])


@router.post("", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
def create_subject(
    data: SubjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SubjectService(db)
    return service.create_subject(current_user.id, data)


@router.get("", response_model=list[SubjectResponse])
def list_subjects(
    pagination: PaginationParams = Depends(pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SubjectService(db)
    return service.list_subjects(current_user.id, pagination.skip, pagination.page_size)


@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SubjectService(db)
    return service.get_subject(current_user.id, subject_id)


@router.put("/{subject_id}", response_model=SubjectResponse)
def update_subject(
    subject_id: int,
    data: SubjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SubjectService(db)
    return service.update_subject(current_user.id, subject_id, data)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SubjectService(db)
    service.delete_subject(current_user.id, subject_id)
    # 204 No Content: successful DELETE with nothing to return in the body —
    # this is the standard REST convention.
