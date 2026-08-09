"""Status and control routes for the SDR backend."""

from __future__ import annotations

from fastapi import APIRouter

from backend.api.schemas.status import StatusResponse
from backend.control_service import control_service
from backend.state import STATE
from backend.config import SETTINGS

router = APIRouter(prefix="/api", tags=["status"])


@router.get("/status", response_model=StatusResponse)
def get_status() -> StatusResponse:
    """Expose current backend status."""
    return StatusResponse(status="ok", source=STATE.get("source_name", "SignalGenerator"), running=STATE["running"])


@router.post("/mode/demo")
def set_demo_mode() -> dict[str, object]:
    return control_service.set_source({"source": "demo"})

@router.post("/mode/live")
def set_live_mode() -> dict[str, object]:
    return control_service.set_source({"source": "live"})


@router.post("/demo/profile")
def set_demo_profile(payload: dict[str, object]) -> dict[str, object]:
    mode = str(payload.get("mode", "single_tone"))
    STATE["demo_profile"] = mode
    receiver = STATE.get("receiver")
    if receiver is not None and hasattr(receiver, "source") and hasattr(receiver.source, "set_mode"):
        receiver.source.set_mode(mode)
    return {"status": "demo_profile_updated", "mode": mode}
