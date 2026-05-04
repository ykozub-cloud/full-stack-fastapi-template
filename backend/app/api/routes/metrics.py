"""Aggregate insights for the dashboard.

A single read-only endpoint gated by `METRICS_VIEW` so admins and
managers can see headline numbers about the platform.
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlmodel import col, func, select

from app.api.deps import SessionDep, require_permission
from app.core.permissions import Permission
from app.models import Item, User

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get(
    "/insights",
    dependencies=[Depends(require_permission(Permission.METRICS_VIEW))],
)
def get_insights(session: SessionDep) -> dict[str, int]:
    """Return platform-wide counts. Visible to admins and managers."""
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    return {
        "user_count": session.exec(select(func.count()).select_from(User)).one(),
        "item_count": session.exec(select(func.count()).select_from(Item)).one(),
        "recent_signups": session.exec(
            select(func.count())
            .select_from(User)
            .where(col(User.created_at) >= week_ago)
        ).one(),
    }
