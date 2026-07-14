# ==========================================================================
# app/models/__init__.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   SQLAlchemy's Base.metadata.create_all() only creates tables for models
#   that have actually been IMPORTED somewhere by the time it runs. If a
#   model file is never imported, its table silently never gets created.
#
#   Importing every model here means `from app import models` (done once
#   in main.py) is enough to register all tables — you don't have to
#   remember to import each new model file manually in main.py.
# ==========================================================================

from app.models.user import User          # noqa: F401
from app.models.subject import Subject    # noqa: F401
from app.models.note import Note          # noqa: F401
from app.models.task import Task          # noqa: F401
from app.models.pdf_document import PDFDocument  # noqa: F401
