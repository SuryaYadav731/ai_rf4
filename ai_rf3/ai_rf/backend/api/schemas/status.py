"""Pydantic response models for backend status endpoints."""

from __future__ import annotations

from pydantic import BaseModel


class StatusResponse(BaseModel):
    """Status payload returned by the backend."""

    status: str
    source: str
    running: bool
