# ==========================================================================
# app/middleware/error_handlers.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Translates domain exceptions (app/core/exceptions.py) into proper HTTP
#   responses in ONE place, so services can stay HTTP-agnostic (see the
#   header comment in core/exceptions.py). Without this, every router
#   would need repetitive try/except blocks around every service call.
#
# HOW THIS CONNECTS:
#   Registered on the FastAPI app in main.py via
#   `app.add_exception_handler(NotFoundException, not_found_handler)`.
#   FastAPI automatically catches these exceptions wherever they're raised
#   (services, repositories) and routes them here — no need to catch them
#   manually in every router function.
# ==========================================================================

from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
)


async def not_found_handler(request: Request, exc: NotFoundException) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": exc.message})


async def unauthorized_handler(request: Request, exc: UnauthorizedException) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": exc.message},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def forbidden_handler(request: Request, exc: ForbiddenException) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": exc.message})


async def conflict_handler(request: Request, exc: ConflictException) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": exc.message})


def register_exception_handlers(app) -> None:
    """
    Called once from main.py at startup. Keeping registration in a single
    function (rather than inline in main.py) keeps main.py focused purely
    on wiring things together, not on defining handler logic.
    """
    app.add_exception_handler(NotFoundException, not_found_handler)
    app.add_exception_handler(UnauthorizedException, unauthorized_handler)
    app.add_exception_handler(ForbiddenException, forbidden_handler)
    app.add_exception_handler(ConflictException, conflict_handler)
