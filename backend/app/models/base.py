# ==========================================================================
# app/models/base.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Almost every table needs the same boilerplate columns: an id,
#   created_at, updated_at, and a soft-delete flag. Instead of repeating
#   these in every model (User, Note, Subject, Task...), we define them
#   ONCE in a mixin class and inherit from it everywhere.
#
# WHY THIS ARCHITECTURE:
#   - Consistency: every table behaves the same way for auditing/deletion.
#   - Soft delete: instead of actually DELETEing rows (which destroys data
#     permanently and breaks foreign key history), we set `is_deleted=True`.
#     This is standard in production systems because:
#       1. Users expect "undo"/recovery for accidental deletes
#       2. You keep an audit trail
#       3. You avoid FK constraint errors when deleting rows other rows
#          reference (e.g. deleting a Subject that has Notes)
#     Repositories filter `WHERE is_deleted = false` by default.
#
# HOW THIS CONNECTS:
#   Every model in app/models/ inherits from `Base, TimestampMixin`.
# ==========================================================================

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    """
    Mixin (not a table itself) adding common audit/soft-delete columns.
    Using SQLAlchemy 2.0's typed `Mapped[...]` style — this is the
    current recommended ORM syntax (gives you IDE type-checking on
    model attributes, e.g. `note.title` is known to be `str`).
    """

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),  # auto-updates on every UPDATE
        nullable=False,
    )

    # Soft delete flag. Indexed because repositories will filter on this
    # column on almost every query (WHERE is_deleted = false).
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
