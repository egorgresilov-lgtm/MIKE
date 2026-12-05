import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, SessionLocal
from app.models import User
from app.services.auth import get_password_hash
from app.routers import alerts, checks, monitors, auth
from app.services.monitoring import run_all_checks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AppMonitor",
    description="API для мониторинга веб-приложений",
    version="1.0.0",
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if not request.url.path.startswith(("/docs", "/redoc")):
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return response


app.include_router(auth.router)
app.include_router(monitors.router)
app.include_router(checks.router)
app.include_router(alerts.router)


def init_default_user():
    """Create the configured admin user if credentials are provided."""
    if not settings.admin_password:
        logger.warning("ADMIN_PASSWORD is not set; default user was not created")
        return

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == settings.admin_username).first()
        if not user:
            user = User(
                username=settings.admin_username,
                hashed_password=get_password_hash(settings.admin_password),
            )
            db.add(user)
            db.commit()
            logger.info("Configured admin user created")
    finally:
        db.close()


@app.on_event("startup")
async def startup():
    init_db()
    init_default_user()
    logger.info("Database initialized")

    # Start background monitoring task
    asyncio.create_task(run_all_checks())
    logger.info(
        "Background monitoring started (interval: %ds)",
        settings.check_interval_seconds,
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {
        "name": "AppMonitor",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "monitors": "/monitors",
            "checks": "/checks",
            "alerts": "/alerts",
        },
    }
