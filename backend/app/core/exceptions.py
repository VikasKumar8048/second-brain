# ==========================================================================
# app/core/exceptions.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   Services raise these DOMAIN-level exceptions instead of HTTPException
#   directly. This keeps services decoupled from FastAPI/HTTP — a service
#   shouldn't need to know what a "404" is, only that "this resource
#   wasn't found". Routers catch these and translate them to HTTP
#   responses (see app/middleware/error_handlers.py).
#
#   Why this matters long-term: if you ever expose this business logic
#   through something other than HTTP (a CLI tool, a background worker,
#   a GraphQL layer), the services still work unchanged.
# ==========================================================================


class AppException(Exception):
    """Base class for all custom application exceptions."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    """Raised when a requested resource doesn't exist (or isn't visible to this user)."""
    pass


class UnauthorizedException(AppException):
    """Raised for authentication failures (bad credentials, invalid/expired token)."""
    pass


class ForbiddenException(AppException):
    """Raised when a user is authenticated but not allowed to access/modify a resource."""
    pass


class ConflictException(AppException):
    """Raised for uniqueness violations, e.g. registering with an email already in use."""
    pass
