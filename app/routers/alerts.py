from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, Monitor
from app.services.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/")
def list_alerts(
    current_user: User = Depends(get_current_user),
    monitor_id: Optional[int] = Query(None, description="Filter by monitor ID"),
    status: Optional[str] = Query(None, description="Filter by alert status"),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """List alerts."""
    query = (
        select(Alert)
        .order_by(desc(Alert.created_at))
        .limit(limit)
    )

    if monitor_id is not None:
        query = query.where(Alert.monitor_id == monitor_id)

    if status is not None:
        query = query.where(Alert.status == status)

    alerts = db.execute(query).scalars().all()
    return alerts


@router.get("/{alert_id}")
def get_alert(alert_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a specific alert."""
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
