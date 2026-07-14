# ==========================================================================
# app/main.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   The single entrypoint that WIRES the whole app together: creates the
#   FastAPI instance, registers middleware (CORS), registers exception
#   handlers, includes all routers, and (for dev only) creates DB tables.
#
#   This file should stay THIN. It doesn't contain business logic or route
#   handlers — those live in routers/services. main.py's only job is
#   assembly.
#
# WHY create_all() HERE IS DEV-ONLY:
#   Base.metadata.create_all(engine) is convenient for local development
#   (tables appear automatically on first run) but is NOT how production
#   schema changes are managed. In production you use Alembic migrations
#   (`alembic upgrade head`) so schema changes are versioned, reviewable,
#   and reversible. We'll introduce Alembic properly as a "next milestone"
#   — for now this keeps local setup friction-free.
#
# HOW TO RUN LOCALLY:
#   uvicorn app.main:app --reload
#   Then visit http://localhost:8000/docs for interactive Swagger UI.
# ==========================================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401  (imports all models so create_all sees them)
from app.core.config import settings
from app.database.database import Base, engine
from app.middleware.error_handlers import register_exception_handlers
from app.routers import auth, dashboard, notes, pdfs, subjects, tasks

app = FastAPI(
    title="Second Brain API",
    description="Your Personal AI Knowledge Operating System — backend API.",
    version="0.1.0",
)

# --- CORS ---
# Without this, a browser running the Next.js frontend on localhost:3000
# would be blocked from calling the API on localhost:8000 (different
# origin = different port). allow_credentials=True is required because
# we send the Authorization header with each request.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Exception handlers ---
# Translates our domain exceptions (NotFoundException, etc.) into proper
# HTTP responses. See app/middleware/error_handlers.py for details.
register_exception_handlers(app)

# --- Routers ---
# Each router owns one resource/feature area. Adding a new feature later
# (e.g. `ai_chat.py`) means creating one new router file and one line here
# — nothing else in this file changes.
app.include_router(auth.router)
app.include_router(subjects.router)
app.include_router(notes.router)
app.include_router(tasks.router)
app.include_router(pdfs.router)
app.include_router(dashboard.router)


@app.on_event("startup")
def on_startup():
    """
    DEV-ONLY table creation. See file header for why this isn't used
    in production (Alembic migrations instead).
    """
    Base.metadata.create_all(bind=engine)


@app.get("/", tags=["Health"])
def root():
    """Basic health check — useful for load balancers / uptime monitors later."""
    return {"status": "ok", "service": "second-brain-api", "environment": settings.ENVIRONMENT}
