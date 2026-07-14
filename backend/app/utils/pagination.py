# ==========================================================================
# app/utils/pagination.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Every list endpoint (notes, tasks, subjects) needs page/page_size query
#   params. Defining this ONCE as a reusable dependency avoids repeating
#   `page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)`
#   in every router function signature.
# ==========================================================================

from dataclasses import dataclass

from fastapi import Query


@dataclass
class PaginationParams:
    page: int
    page_size: int

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.page_size


def pagination_params(
    page: int = Query(1, ge=1, description="Page number, starting at 1"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
) -> PaginationParams:
    return PaginationParams(page=page, page_size=page_size)
