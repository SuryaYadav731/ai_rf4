"""Route registration for the FastAPI backend."""

from __future__ import annotations

from fastapi import FastAPI

from .status import router as status_router
from .devices import router as devices_router
from .recording import router as recording_router
from .system import router as system_router
from .classification import router as classification_router
from .pipeline import router as pipeline_router
from .sdr import router as sdr_router
from .diagnostics import router as diagnostics_router


def register_routes(app: FastAPI) -> None:
    """Attach all API routers to the application."""
    app.include_router(status_router)
    app.include_router(devices_router)
    app.include_router(recording_router)
    app.include_router(system_router)
    app.include_router(classification_router)
    app.include_router(pipeline_router)
    app.include_router(sdr_router)
    app.include_router(diagnostics_router)
