import asyncio
import logging
from datetime import datetime, timezone
from urllib.parse import urljoin

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Monitor, CheckHistory, Alert, AlertStatus
from app.services.url_security import UnsafeMonitorURLError, validate_public_http_url

logger = logging.getLogger(__name__)


async def _request_monitor_status(client: httpx.AsyncClient, method: str, url: str) -> int:
    current_method = method.upper()
    current_url = url

    for redirect_count in range(11):
        await asyncio.to_thread(validate_public_http_url, current_url)
        request = client.build_request(current_method, current_url)
        response = await client.send(request, stream=True, follow_redirects=False)
        location = response.headers.get("location")

        if response.status_code not in {301, 302, 303, 307, 308} or not location:
            status_code = response.status_code
            await response.aclose()
            return status_code

        if redirect_count == 10:
            await response.aclose()
            raise UnsafeMonitorURLError("Monitor exceeded the redirect limit")

        current_url = urljoin(str(response.url), location)
        await response.aclose()
        if response.status_code == 303 or (
            response.status_code in {301, 302} and current_method not in {"GET", "HEAD"}
        ):
            current_method = "GET"

    raise UnsafeMonitorURLError("Monitor exceeded the redirect limit")


async def check_monitor(db: Session, monitor: Monitor) -> dict:
    """Perform a single health check against a monitor's URL."""
    result = {
        "status_code": None,
        "response_time_ms": None,
        "is_up": False,
        "error_message": None,
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds,
            trust_env=False,
        ) as client:
            start = asyncio.get_event_loop().time()
            status_code = await _request_monitor_status(client, monitor.method, monitor.url)
            elapsed_ms = (asyncio.get_event_loop().time() - start) * 1000

            result["status_code"] = status_code
            result["response_time_ms"] = round(elapsed_ms, 2)
            result["is_up"] = 200 <= status_code < 400

    except UnsafeMonitorURLError as exc:
        result["error_message"] = str(exc)
        logger.warning("Monitor '%s' blocked by URL policy", monitor.name)
    except httpx.TimeoutException:
        result["error_message"] = "Request timed out"
        logger.warning("Monitor '%s': timeout", monitor.name)
    except httpx.RequestError as exc:
        result["error_message"] = "Request failed"
        logger.warning("Monitor '%s': request failed (%s)", monitor.name, type(exc).__name__)
    except Exception as exc:
        result["error_message"] = "Internal check error"
        logger.error("Monitor '%s': unexpected error (%s)", monitor.name, type(exc).__name__)

    # Save check history
    check = CheckHistory(
        monitor_id=monitor.id,
        status_code=result["status_code"],
        response_time_ms=result["response_time_ms"],
        is_up=result["is_up"],
        error_message=result["error_message"],
        checked_at=datetime.now(timezone.utc),
    )
    db.add(check)

    # Update monitor last state
    monitor.last_checked_at = datetime.now(timezone.utc)
    monitor.last_status_code = result["status_code"]
    monitor.last_response_time_ms = result["response_time_ms"]
    monitor.is_up = result["is_up"]

    db.commit()
    db.refresh(monitor)
    return result


async def check_monitor_with_alerts(db: Session, monitor: Monitor):
    """Check a monitor and generate alerts on state transitions."""
    prev_is_up = monitor.is_up
    result = await check_monitor(db, monitor)

    if prev_is_up is not None and prev_is_up != result["is_up"]:
        if result["is_up"]:
            alert = Alert(
                monitor_id=monitor.id,
                status=AlertStatus.RECOVERED,
                message="Site recovered - status {}".format(result["status_code"]),
            )
        else:
            error_msg = result.get("error_message") or "status {}".format(result.get("status_code"))
            alert = Alert(
                monitor_id=monitor.id,
                status=AlertStatus.CRITICAL,
                message="Site down - {}".format(error_msg),
            )
        db.add(alert)
        db.commit()
        logger.info("Alert for monitor '%s': %s", monitor.name, alert.message)


async def run_all_checks():
    """Background task: check all enabled monitors."""
    from app.database import SessionLocal

    while True:
        db = SessionLocal()
        try:
            monitors = db.execute(
                select(Monitor).where(Monitor.is_enabled == True)
            ).scalars().all()

            for monitor in monitors:
                try:
                    await check_monitor_with_alerts(db, monitor)
                except Exception as exc:
                    logger.error("Error checking monitor %d: %s", monitor.id, exc)

            db.commit()
        except Exception as exc:
            logger.error("Error in run_all_checks: %s", exc)
            db.rollback()
        finally:
            db.close()

        await asyncio.sleep(settings.check_interval_seconds)
