from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Monitor
from app.schemas import (
    MonitorCreate,
    MonitorUpdate,
    MonitorResponse,
    MonitorStats,
)
from app.services.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/monitors", tags=["monitors"])


@router.get("/", response_model=list[MonitorResponse])
def list_monitors(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """List all monitors."""
    return db.query(Monitor).order_by(Monitor.created_at.desc()).all()


@router.get("/stats", response_model=MonitorStats)
def get_monitor_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get aggregate monitoring statistics."""
    total = db.query(func.count(Monitor.id)).scalar() or 0
    monitors_up = (
        db.query(func.count(Monitor.id))
        .where(Monitor.is_enabled == True, Monitor.is_up == True)  # noqa: E712
        .scalar() or 0
    )
    monitors_down = (
        db.query(func.count(Monitor.id))
        .where(Monitor.is_enabled == True, Monitor.is_up == False)  # noqa: E712
        .scalar() or 0
    )
    monitors_disabled = (
        db.query(func.count(Monitor.id))
        .where(Monitor.is_enabled == False)  # noqa: E712
        .scalar() or 0
    )

    avg_resp = (
        db.query(func.avg(Monitor.last_response_time_ms))
        .where(Monitor.last_response_time_ms.isnot(None))
        .scalar()
    )

    return MonitorStats(
        total_monitors=total,
        monitors_up=monitors_up,
        monitors_down=monitors_down,
        monitors_disabled=monitors_disabled,
        avg_response_time_ms=round(avg_resp, 2) if avg_resp else None,
    )


@router.post("/", response_model=MonitorResponse, status_code=201)
def create_monitor(data: MonitorCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new monitor."""
    monitor = Monitor(**data.model_dump())
    db.add(monitor)
    db.commit()
    db.refresh(monitor)
    return monitor


@router.get("/{monitor_id}", response_model=MonitorResponse)
def get_monitor(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a monitor by ID."""
    monitor = db.get(Monitor, monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    return monitor


@router.put("/{monitor_id}", response_model=MonitorResponse)
def update_monitor(monitor_id: int, data: MonitorUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update a monitor."""
    monitor = db.get(Monitor, monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(monitor, key, value)

    db.commit()
    db.refresh(monitor)
    return monitor


@router.delete("/{monitor_id}", status_code=204)
def delete_monitor(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Delete a monitor."""
    monitor = db.get(Monitor, monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")

    db.delete(monitor)
    db.commit()


@router.post("/{monitor_id}/check", response_model=MonitorResponse)
def trigger_manual_check(monitor_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Manually trigger a check for a monitor."""
    from app.services.monitoring import check_monitor_with_alerts

    monitor = db.get(Monitor, monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")

    import asyncio
    asyncio.create_task(check_monitor_with_alerts(db, monitor))

    db.refresh(monitor)
    return monitor
