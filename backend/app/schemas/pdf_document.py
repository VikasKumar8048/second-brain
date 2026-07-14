# ==========================================================================
# app/schemas/pdf_document.py
# --------------------------------------------------------------------------
# WHY THERE'S NO "PDFDocumentCreate" SCHEMA:
#   PDF uploads come through `UploadFile` (multipart/form-data), not JSON,
#   so FastAPI handles that differently (see routers/pdfs.py). This schema
#   only defines the RESPONSE shape returned after a successful upload.
# ==========================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PDFDocumentResponse(BaseModel):
    id: int
    original_filename: str
    file_size_bytes: int
    content_type: str
    is_processed: bool
    owner_id: int
    subject_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
