# ==========================================================================
# app/routers/pdfs.py
# --------------------------------------------------------------------------
# WHY `UploadFile` INSTEAD OF A PYDANTIC SCHEMA FOR CREATE:
#   File uploads use `multipart/form-data`, not JSON — FastAPI's UploadFile
#   type handles this natively and streams the file efficiently instead of
#   loading the whole thing into memory as a request body.
# ==========================================================================

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.pdf_document import PDFDocumentResponse
from app.services.pdf_service import PDFService
from app.utils.pagination import PaginationParams, pagination_params

router = APIRouter(prefix="/api/v1/pdfs", tags=["PDF Documents"])


@router.post("", response_model=PDFDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    file: UploadFile = File(...),
    subject_id: int | None = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = PDFService(db)
    try:
        return await service.upload_pdf(current_user.id, file, subject_id)
    except ValueError as e:
        # Validation errors from the service (bad file type, too large)
        # map to 400 Bad Request — a client-fixable input error.
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=list[PDFDocumentResponse])
def list_pdfs(
    pagination: PaginationParams = Depends(pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = PDFService(db)
    return service.list_pdfs(current_user.id, pagination.skip, pagination.page_size)


@router.delete("/{pdf_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pdf(
    pdf_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = PDFService(db)
    service.delete_pdf(current_user.id, pdf_id)
