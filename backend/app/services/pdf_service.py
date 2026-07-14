# ==========================================================================
# app/services/pdf_service.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Handles PDF upload: saving the file to disk and recording metadata in
#   the DB. AI processing (text extraction, embeddings) is explicitly NOT
#   implemented — see the `is_processed` flag on the model, which future
#   code will use once a processing pipeline exists.
#
# WHY LOCAL DISK STORAGE FOR NOW:
#   Storing files in AWS S3 is the production approach, but that requires
#   AWS credentials/infra we haven't introduced yet (it's in "Future
#   Features"). Storing to a local `uploads/` folder now, behind a
#   service method, means swapping to S3 later only requires rewriting
#   THIS file — routers/schemas/models stay untouched, because
#   `storage_path` was designed to be storage-backend-agnostic.
# ==========================================================================

import os
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.pdf_document import PDFDocument
from app.repositories.pdf_repository import PDFRepository

UPLOAD_DIR = "uploads/pdfs"
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB cap — prevents disk-filling abuse


class PDFService:
    def __init__(self, db: Session):
        self.db = db
        self.pdf_repo = PDFRepository(db)
        os.makedirs(UPLOAD_DIR, exist_ok=True)

    async def upload_pdf(
        self, owner_id: int, file: UploadFile, subject_id: int | None
    ) -> PDFDocument:
        if file.content_type != "application/pdf":
            raise ValueError("Only PDF files are allowed.")

        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE_BYTES:
            raise ValueError("File exceeds the 20MB size limit.")

        # Generate a unique filename on disk to avoid collisions between
        # users uploading files with the same original name.
        unique_name = f"{uuid.uuid4().hex}.pdf"
        disk_path = os.path.join(UPLOAD_DIR, unique_name)

        with open(disk_path, "wb") as f:
            f.write(contents)

        pdf_doc = PDFDocument(
            original_filename=file.filename,
            storage_path=disk_path,
            file_size_bytes=len(contents),
            content_type=file.content_type,
            owner_id=owner_id,
            subject_id=subject_id,
        )
        return self.pdf_repo.create(pdf_doc)

    def list_pdfs(self, owner_id: int, skip: int = 0, limit: int = 20) -> list[PDFDocument]:
        return self.pdf_repo.list_by_owner(owner_id, skip, limit)

    def delete_pdf(self, owner_id: int, pdf_id: int) -> None:
        pdf_doc = self.pdf_repo.get_by_id(pdf_id)
        if not pdf_doc:
            raise NotFoundException("PDF not found.")
        if pdf_doc.owner_id != owner_id:
            raise ForbiddenException("You don't have access to this file.")

        self.pdf_repo.soft_delete(pdf_doc)
        # Note: we intentionally do NOT delete the physical file on soft-delete,
        # so the record can be "restored" later without re-uploading. A real
        # cleanup job (or S3 lifecycle rule) would purge orphaned files after
        # some retention period — a good future task.
