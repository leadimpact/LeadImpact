"""LeadImpact University API.

uv run uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models_registry  # noqa: F401  (registers every model before mappers configure)
from core.config import get_settings
from core.health import router as health_router
from core.logging import configure_logging
from modules.academics.router import router as catalogue_router


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.env)
    app = FastAPI(title="LeadImpact University API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )
    app.include_router(health_router)
    app.include_router(catalogue_router)
    return app


app = create_app()
