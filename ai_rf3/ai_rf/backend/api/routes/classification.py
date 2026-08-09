"""Classification and signal detection routes."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["classification"])


@router.get("/classifier")
def classifier() -> dict[str, object]:
    """Return a lightweight classifier response payload."""
    return {"prediction": "unknown", "confidence": 0.0, "threat_score": 0.0}
