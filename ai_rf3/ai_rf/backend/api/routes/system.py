"""System information and export routes."""

from __future__ import annotations

import os
import psutil
from fastapi import APIRouter

from backend.state import STATE

router = APIRouter(prefix="/api", tags=["system"])


from backend.pipeline_controller import pipeline_controller
from core.shared_queues import IQ_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE

@router.get("/health")
def health() -> dict[str, object]:
    from backend.sdr.sdr_manager import sdr_manager
    process = psutil.Process(os.getpid())

    # Pipeline is considered running when EITHER the legacy demo pipeline is active
    # OR the sdr_manager (live USRP path) is in STREAMING/RUNNING state.
    demo_pipeline_running = (
        pipeline_controller.fft is not None and pipeline_controller.fft.is_alive()
    )
    sdr_pipeline_running = sdr_manager.state in ("STREAMING", "RUNNING")
    pipeline_running = bool(STATE.get("running", False)) and (demo_pipeline_running or sdr_pipeline_running)

    # WebSocket broadcaster is considered running if it has active tasks.
    ws_broadcaster = pipeline_controller.websocket_broadcaster
    ws_running = ws_broadcaster is not None and len(ws_broadcaster.tasks) > 0

    return {
        "status": "ok",
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": psutil.virtual_memory().percent,
        "rss_mb": process.memory_info().rss / (1024 * 1024),
        "mode": STATE.get("mode", "demo"),
        "pipeline_running": pipeline_running,
        "sdr_state": sdr_manager.state,
        "sdr_connected": sdr_manager.driver.connected,
        "rx_stream_active": (
            sdr_manager.stream_manager.thread is not None
            and sdr_manager.stream_manager.thread.is_alive()
        ),
        "threads_running": demo_pipeline_running or sdr_pipeline_running,
        "websocket_running": ws_running,
        "connected_clients": len(ws_broadcaster.tasks) if ws_broadcaster else 0,
        "current_source": STATE.get("source_name", "Unknown"),
        "connection_state": STATE.get("connection_state", "DISCONNECTED"),
        "Queues": {
            "iq": IQ_QUEUE.qsize(),
            "spectrum": SPECTRUM_QUEUE.qsize(),
            "waterfall": WATERFALL_QUEUE.qsize(),
            "spectrogram": SPECTROGRAM_QUEUE.qsize(),
        },
    }


@router.get("/export/png")
def export_png() -> dict[str, object]:
    return {"status": "export_ready", "saved": STATE.get("last_saved", {})}


@router.get("/export/csv")
def export_csv() -> dict[str, object]:
    return {"status": "export_ready"}


@router.get("/export/numpy")
def export_numpy() -> dict[str, object]:
    return {"status": "export_ready"}
