"""Pipeline control and status routes."""

from __future__ import annotations

from fastapi import APIRouter
from backend.pipeline_controller import pipeline_controller
from backend.state import STATE

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])

import traceback

@router.post("/start")
async def start_pipeline() -> dict[str, object]:
    print("[API] POST /api/pipeline/start")
    try:
        return pipeline_controller.start_pipeline()
    except Exception as e:
        traceback.print_exc()
        return {
            "status": "failed",
            "stage": "PipelineStart",
            "exception": str(e),
            "traceback": traceback.format_exc()
        }

@router.post("/stop")
async def stop_pipeline() -> dict[str, object]:
    return pipeline_controller.stop_pipeline()

@router.post("/pause")
async def pause_pipeline() -> dict[str, object]:
    return pipeline_controller.pause_pipeline()

@router.post("/resume")
async def resume_pipeline() -> dict[str, object]:
    return pipeline_controller.resume_pipeline()

@router.post("/reset")
async def reset_pipeline() -> dict[str, object]:
    return pipeline_controller.reset_pipeline()

@router.get("/status")
def pipeline_status() -> dict[str, object]:
    connected_clients = len(pipeline_controller.websocket_broadcaster.tasks) if pipeline_controller.websocket_broadcaster else 0
    return {
        "running": STATE.get("running", False),
        "source": STATE.get("source_name", "SignalGenerator"),
        "receiver_running": pipeline_controller.receiver is not None and pipeline_controller.receiver.is_alive(),
        "fft_running": pipeline_controller.fft is not None and pipeline_controller.fft.is_alive(),
        "statistics_running": pipeline_controller.stats is not None and pipeline_controller.stats.is_alive(),
        "websocket_running": pipeline_controller.websocket_broadcaster is not None and len(pipeline_controller.websocket_broadcaster.tasks) > 0,
        "connected_clients": connected_clients,
        "frame_number": STATE.get("frame_count", 0),
    }
