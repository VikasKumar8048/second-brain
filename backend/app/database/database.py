# ==========================================================================
# app/database/database.py
# --------------------------------------------------------------------------
# WHY THIS FILE EXISTS:
#   This is where the SQLAlchemy "engine" (the actual DB connection pool)
#   and the declarative "Base" class (that all ORM models inherit from)
#   are created. Every model file imports `Base` from here.
#
# WHY THIS ARCHITECTURE:
#   Separating "engine creation" (database.py) from "session management per
#   request" (session.py) is standard FastAPI practice. The engine is
#   created ONCE at app startup and reused; sessions are created PER REQUEST
#   and closed afterward. Mixing these up causes connection leaks.
#
# HOW THIS CONNECTS:
#   - app/models/*.py: `class User(Base): ...`
#   - app/database/session.py: uses `engine` to create per-request Sessions
#   - app/main.py: calls Base.metadata.create_all(engine) on startup
#     (for dev; in production you'd use Alembic migrations instead)
# ==========================================================================

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

from app.core.config import settings

# The engine manages a pool of DB connections. `pool_pre_ping=True` checks
# that a connection is alive before using it — prevents "connection was
# closed by the server" errors after long idle periods (common with
# managed Postgres like AWS RDS, which can drop idle connections).
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Base is the parent class every ORM model inherits from. SQLAlchemy uses
# it to track all your table definitions so it knows what to create.
Base = declarative_base()
