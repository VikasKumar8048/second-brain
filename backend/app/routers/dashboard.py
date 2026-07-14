# ==========================================================================
# app/routers/dashboard.py
# --------------------------------------------------------------------------
# Single aggregate endpoint so the frontend's dashboard page loads with
# ONE API call instead of five (subjects, notes, tasks, counts...).
# ==========================================================================

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = DashboardService(db)
    return service.get_dashboard(current_user.id)
