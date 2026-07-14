# Second Brain
### Your Personal AI Knowledge Operating System

A long-term learning project: a production-style full-stack app you'll keep
extending as you learn Backend Engineering, DevOps, Cloud, and AI Engineering.
Every architectural decision below is made to make FUTURE additions (Docker,
Redis, RAG, LangGraph, AWS, Kubernetes...) additive, not rewrites.

---

## Project structure

```
second-brain/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py          # App assembly: middleware, routers, startup
│   │   ├── core/             # Config, security (JWT/hashing), exceptions
│   │   ├── database/         # SQLAlchemy engine + per-request sessions
│   │   ├── models/            # SQLAlchemy ORM models (DB tables)
│   │   ├── schemas/           # Pydantic request/response contracts
│   │   ├── repositories/      # Raw DB queries, no business logic
│   │   ├── services/          # Business logic, ownership checks
│   │   ├── routers/           # HTTP endpoints (thin — call services)
│   │   ├── middleware/        # Auth dependency, global error handlers
│   │   └── utils/             # Shared helpers (pagination, etc.)
│   └── requirements.txt
│
└── frontend/                 # Next.js (App Router) application
    ├── app/
    │   ├── (auth)/            # Login, register — no sidebar
    │   └── (dashboard)/       # Dashboard, Subjects, Notes, Tasks, Profile
    ├── components/
    │   ├── ui/                # shadcn-style primitives (Button, Card, ...)
    │   ├── layout/             # Sidebar
    │   └── shared/             # AuthProvider, ProtectedRoute
    ├── hooks/                  # useAuth, useSubjects, useNotes, useTasks...
    ├── lib/                    # API client, auth token storage, Zustand store
    └── types/                  # Shared TypeScript types (mirror backend schemas)
```

### Why this layering (Router → Service → Repository)

- **Router**: parses HTTP input, calls a service, returns a response. No business logic.
- **Service**: enforces business rules (ownership checks, validation) and raises
  domain exceptions (`NotFoundException`, `ForbiddenException`, ...).
- **Repository**: talks to the database. Knows SQLAlchemy, nothing about HTTP.

This means you can unit-test business logic without spinning up FastAPI, and
swapping a data source later (e.g. adding a vector DB alongside Postgres)
only touches the repository layer.

---

## Getting started

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env .env
# Edit .env: set DATABASE_URL to your local Postgres, and a real JWT_SECRET_KEY
# Generate a secret: openssl rand -hex 32

# Make sure Postgres is running and the database in DATABASE_URL exists, e.g.:
#   createdb second_brain_db

uvicorn app.main:app --reload
```

API docs (Swagger UI): http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local   # points at http://localhost:8000 by default
npm run dev
```

App: http://localhost:3000

---

## Database design notes

- Every table has `id`, `created_at`, `updated_at`, `is_deleted` (see
  `app/models/base.py`) — soft delete instead of hard delete, standard in
  production systems (audit trail, recoverability, avoids FK breakage).
- Foreign keys are indexed wherever they're queried on (owner_id, subject_id).
- `Task.priority` / `Task.status` use native Postgres ENUMs via SQLAlchemy,
  not raw strings — invalid values are rejected at the database level.

---

## Roadmap (architecture is ready, not yet implemented)

These are deliberately **not** built yet, so the current codebase stays
simple and reviewable. Each is designed to slot in without restructuring
what exists:

| Feature | Where it plugs in |
|---|---|
| **Alembic migrations** | Replace `Base.metadata.create_all()` in `main.py` — first real "production habit" upgrade to make |
| **Docker** | Containerize backend + frontend + Postgres via `docker-compose.yml` |
| **Redis** | Cache dashboard aggregates / rate-limit auth endpoints |
| **CI/CD** | GitHub Actions: lint, test, build on every PR |
| **AWS** | S3 for PDF storage (swap `PDFService`'s local-disk logic only), RDS for Postgres |
| **pgvector / Vector DB** | New `document_chunks` table referencing `PDFDocument`; `is_processed` flag already exists on the model |
| **RAG / Semantic search** | Upgrade `NoteRepository.search_notes()` and the `/notes/search` endpoint — same URL, smarter backend |
| **AI Chat / Agents / LangGraph** | New `ai_chat.py` router + `AIChatService`, following the same layered pattern |
| **Kubernetes** | Once Dockerized, add manifests/Helm charts for deployment |

## Suggested learning order

1. Get the app running locally, read through every file's comments
2. Add Alembic migrations (your first schema versioning workflow)
3. Write backend tests (pytest) for the service layer
4. Dockerize backend + Postgres with docker-compose
5. Add Redis caching to the dashboard endpoint
6. Set up GitHub Actions CI (lint + test on push)
7. Deploy to a cloud provider (Railway/Render first, then AWS)
8. Add pgvector + real semantic search
9. Build the RAG pipeline for PDF Q&A
10. Add an AI agent layer (LangChain/LangGraph) on top

Take these one at a time. Each is a real, resume-worthy milestone.
