from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import SessionLocal, engine
from app.core.logging import configure_logging
from app.models import Base
from app.services.seed import run_seed

settings = get_settings()
configure_logging(debug=settings.debug)

limiter = Limiter(key_func=get_remote_address, default_limits=["180/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.validate_runtime_security()
    # Ensure schema exists in dev mode (Alembic migrations are authoritative in staging/prod)
    if settings.is_sqlite or settings.environment == "development":
        Base.metadata.create_all(bind=engine)
    if settings.seed_demo_data:
        db = SessionLocal()
        try:
            run_seed(db)
        finally:
            db.close()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.app_name} API",
        description=(
            "Hyperlocal News & Public Intelligence Platform for India. "
            "Built with canonical LGD geography, copyright-safe RSS ingestion, "
            "modular LangGraph-compatible processing, and transparent TrustLayer verification."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return response

    if settings.storage_provider == "local":
        storage_dir = Path(settings.storage_local_dir)
        storage_dir.mkdir(parents=True, exist_ok=True)
        app.mount("/storage", StaticFiles(directory=str(storage_dir)), name="storage")

    @app.get("/", tags=["Root"])
    def root():
        return {
            "service": settings.app_name,
            "version": "0.1.0",
            "docs": "/docs",
            "api": settings.api_v1_prefix,
        }

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
