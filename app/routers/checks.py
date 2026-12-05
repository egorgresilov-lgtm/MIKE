from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CheckHistory, Monitor
from app.services.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/checks", tags=["checks"])


@router.get("/")
def list_checks(
    current_user: User = Depends(get_current_user),
    monitor_id: Optional[int] = Query(None, description="Filter by monitor ID"),
    limit: int = Query(50, ge=1, le=500),
    since: Optional[datetime] = Query(None, description="Filter checks since this time (ISO format)"),
    db: Session = Depends(get_db),
):
    """List check history entries."""
    query = select(CheckHistory).order_by(desc(CheckHistory.checked_at))

    if monitor_id is not None:
        query = query.where(CheckHistory.monitor_id == monitor_id)

    if since is not None:
        query = query.where(CheckHistory.checked_at >= since)

    checks = db.execute(query.limit(limit)).scalars().all()
    return checks


@router.get("/{check_id}")
def get_check(check_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a specific check history entry."""
    check = db.get(CheckHistory, check_id)
    if not check:
        raise HTTPException(status_code=404, detail="Check not found")
    return check


@router.get("/monitor/{monitor_id}/latest")
def get_latest_check(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get the latest check for a monitor."""
    monitor = db.get(Monitor, monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")

    check = db.execute(
        select(CheckHistory)
        .where(CheckHistory.monitor_id == monitor_id)
        .order_by(desc(CheckHistory.checked_at))
        .limit(1)
    ).scalar_one_or_none()

    if not check:
        return {"message": "No checks recorded yet"}

    return check
