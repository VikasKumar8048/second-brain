# ==========================================================================
# app/database/session.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   FastAPI needs a way to hand each incoming request its own DB "session"
#   (a unit-of-work / transaction scope) and guarantee it's closed
#   afterward — even if the request raises an exception.
#
# WHY THIS APPROACH:
#   `get_db()` is a FastAPI "dependency" using the yield pattern:
#     1. Code before `yield` runs BEFORE the route handler
#     2. The yielded value (the session) is injected into the route
#     3. Code after `yield` runs AFTER the route handler finishes
#        (in a `finally`, so it runs even on error) — this is what
#        guarantees the connection is returned to the pool.
#
# HOW THIS CONNECTS:
#   Every router endpoint that touches the DB declares:
#     `db: Session = Depends(get_db)`
#   FastAPI calls get_db() for us and injects the session automatically.
# ==========================================================================

from sqlalchemy.orm import Session, sessionmaker

from app.database.database import engine

# sessionmaker is a factory that produces new Session objects bound to our engine.
# autocommit=False / autoflush=False are the standard, explicit defaults —
# we want to control exactly when writes are flushed/committed (in services).
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """
    FastAPI dependency that provides a database session for a single request
    and ensures it's always closed afterward, preventing connection leaks.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
