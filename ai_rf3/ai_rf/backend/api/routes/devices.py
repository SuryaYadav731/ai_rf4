"""Device-related routes for the backend."""

from __future__ import annotations

from fastapi import APIRouter

from backend.config import SETTINGS
from backend.control_service import control_service
from backend.pipeline_controller import pipeline_controller
from backend.state import STATE

router = APIRouter(prefix="/api", tags=["devices"])


@router.get("/devices")
def list_devices() -> dict[str, object]:
    """Return device availability and current source information."""
    return {
        "source": STATE.get("source_name", SETTINGS.source_name),
        "source_type": STATE.get("source_type", SETTINGS.source_type),
        "usrp_ip": STATE.get("usrp_ip", SETTINGS.usrp_ip),
        "connected": True,
        "frequency": STATE.get("frequency", 433.92e6),
        "sample_rate": STATE.get("sample_rate", 2e6),
        "gain": STATE.get("gain", 20),
        "mode": STATE.get("mode", "demo"),
    }


@router.get("/settings")
def get_settings() -> dict[str, object]:
    """Return backend settings."""
    return {"source": SETTINGS.source_name, "usrp_ip": SETTINGS.usrp_ip}


@router.get("/device/status")
def device_status() -> dict[str, object]:
    return control_service.get_device_status()


@router.get("/device/info")
def device_info() -> dict[str, object]:
    return control_service.get_device_info()


@router.post("/source")
def set_source(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_source(payload)

@router.post("/source/live")
def set_source_live() -> dict[str, object]:
    try:
        from backend.pipeline_controller import pipeline_controller
        if pipeline_controller.receiver:
            pipeline_controller.receiver.set_source(source_type="live")
        else:
            STATE["mode"] = "live"
            
        return {"status": "success", "mode": "live"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.post("/source/demo")
def set_source_demo() -> dict[str, object]:
    try:
        from backend.pipeline_controller import pipeline_controller
        if pipeline_controller.receiver:
            pipeline_controller.receiver.set_source(source_type="demo")
        else:
            STATE["mode"] = "demo"
            
        return {"status": "success", "mode": "demo"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/frequency")
def set_frequency(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_frequency(payload)


@router.post("/sample-rate")
def set_sample_rate(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_sample_rate(payload)


@router.post("/gain")
def set_gain(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_gain(payload)


@router.post("/window")
def set_window(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_window(payload)


@router.post("/fft-size")
def set_fft_size(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_fft_size(payload)


@router.post("/bandwidth")
def set_bandwidth(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_bandwidth(payload)


@router.post("/antenna")
def set_antenna(payload: dict[str, object]) -> dict[str, object]:
    return control_service.set_antenna(payload)


@router.post("/clear")
def clear_backend() -> dict[str, object]:
    return control_service.clear()


@router.post("/reset")
def reset_backend() -> dict[str, object]:
    control_service.reset()
    return pipeline_controller.reset_pipeline()


@router.post("/start")
def start_backend() -> dict[str, object]:
    return pipeline_controller.start_pipeline()


@router.post("/stop")
def stop_backend() -> dict[str, object]:
    return pipeline_controller.stop_pipeline()


@router.post("/pause")
def pause_backend() -> dict[str, object]:
    return pipeline_controller.pause_pipeline()


@router.post("/resume")
def resume_backend() -> dict[str, object]:
    return pipeline_controller.resume_pipeline()
