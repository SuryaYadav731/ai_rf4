"""SDR Connection and Control Routes."""

import traceback
import logging

from fastapi import APIRouter
from backend.sdr.sdr_manager import sdr_manager
from backend.state import STATE
from backend.pipeline_controller import pipeline_controller

logger = logging.getLogger("api.sdr")

router = APIRouter(prefix="/api/sdr", tags=["sdr"])


@router.post("/connect")
def sdr_connect(payload: dict[str, str]) -> dict[str, object]:
    addr = payload.get("addr", "192.168.40.2")
    logger.info(f"[API] POST /api/sdr/connect  addr={addr}")
    try:
        result = sdr_manager.connect(addr)
        if result.get("success"):
            # Mark device as connected in STATE so canStart evaluates to True
            STATE["sdr_connected"] = True
            STATE["connection_state"] = "LIVE_CONNECTED"
            logger.info("[API] /api/sdr/connect SUCCESS — state=LIVE_CONNECTED")
        else:
            STATE["sdr_connected"] = False
            STATE["connection_state"] = "LIVE_ERROR"
            logger.error(f"[API] /api/sdr/connect FAILED: {result.get('error')}")
        return result
    except Exception as e:
        STATE["sdr_connected"] = False
        STATE["connection_state"] = "LIVE_ERROR"
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc(),
            "stage": "sdr_connect",
        }


@router.post("/disconnect")
def sdr_disconnect() -> dict[str, object]:
    logger.info("[API] POST /api/sdr/disconnect")
    STATE["sdr_connected"] = False
    STATE["connection_state"] = "DISCONNECTED"
    result = sdr_manager.disconnect()
    return result


@router.post("/start")
def sdr_start() -> dict[str, object]:
    logger.info("[API] POST /api/sdr/start")

    if sdr_manager.state not in ("CONNECTED", "CONFIGURING", "STREAMING"):
        msg = f"Cannot start: sdr_manager state is '{sdr_manager.state}'. Must be CONNECTED first via /api/sdr/connect."
        logger.error(f"[API] /api/sdr/start REJECTED — {msg}")
        return {"success": False, "error": msg}

    # Step 1 — Configure USRP from current STATE values
    logger.info("[API] /api/sdr/start — Step 1: Configuring USRP...")
    freq = float(STATE.get("frequency", 433.92e6))
    rate = float(STATE.get("sample_rate", 2e6))
    gain = float(STATE.get("gain", 20))
    bandwidth = str(STATE.get("bandwidth", "auto"))
    antenna = str(STATE.get("antenna", "Auto"))

    configured = sdr_manager.configure(freq, rate, gain, bandwidth, antenna)
    if not configured:
        msg = "USRP configure() failed. Check UHD logs."
        logger.error(f"[API] /api/sdr/start — Step 1 FAILED: {msg}")
        return {"success": False, "error": msg}
    logger.info("[API] /api/sdr/start — Step 1: USRP configured OK")

    # Step 2 — Ensure WebSocket broadcaster is wired and running
    ws = pipeline_controller.websocket_broadcaster
    if ws is None:
        from backend.api.websocket import websocket_broadcaster as _ws
        pipeline_controller.set_websocket_broadcaster(_ws)
        ws = _ws
    if not ws.tasks:
        logger.info("[API] /api/sdr/start — Starting WebSocket broadcaster...")
        ws.start()

    # Step 3 — Start the SDR stream + DSP engines
    logger.info("[API] /api/sdr/start — Step 2: Starting stream...")
    try:
        result = sdr_manager.start()
        if result.get("success"):
            STATE["connection_state"] = "LIVE_STREAMING"
            # Also ensure StatisticsManager is running
            from backend.statistics_manager import StatisticsManager
            if pipeline_controller.stats is None or not pipeline_controller.stats.is_alive():
                pipeline_controller.stats = StatisticsManager()
                pipeline_controller.stats.start()
                logger.info("[API] /api/sdr/start — StatisticsManager started")
            logger.info("[API] /api/sdr/start SUCCESS — state=LIVE_STREAMING")
        else:
            STATE["connection_state"] = "LIVE_ERROR"
            logger.error(f"[API] /api/sdr/start FAILED: {result.get('error')}")
        return result
    except Exception as e:
        STATE["connection_state"] = "LIVE_ERROR"
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc(),
            "stage": "sdr_start",
        }


@router.post("/stop")
def sdr_stop() -> dict[str, object]:
    logger.info("[API] POST /api/sdr/stop")
    STATE["connection_state"] = "LIVE_CONNECTED"
    return sdr_manager.stop()


@router.post("/configure")
def sdr_configure(payload: dict[str, object]) -> dict[str, object]:
    freq = float(payload.get("frequency", STATE.get("frequency", 433.92e6)))
    rate = float(payload.get("sample_rate", STATE.get("sample_rate", 2e6)))
    gain = float(payload.get("gain", STATE.get("gain", 20)))
    bandwidth = str(payload.get("bandwidth", STATE.get("bandwidth", "auto")))
    antenna = str(payload.get("antenna", STATE.get("antenna", "Auto")))

    try:
        success = sdr_manager.configure(freq, rate, gain, bandwidth, antenna)
        return {"success": success}
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc(),
            "stage": "sdr_configure",
        }


@router.get("/status")
def sdr_status() -> dict[str, object]:
    status = sdr_manager.get_status()
    status["sdr_connected"] = STATE.get("sdr_connected", False)
    status["connection_state"] = STATE.get("connection_state", "DISCONNECTED")
    status["rx_stream_active"] = (
        sdr_manager.stream_manager.thread is not None
        and sdr_manager.stream_manager.thread.is_alive()
    )
    return status


@router.post("/info")
def sdr_info(payload: dict[str, str]) -> dict[str, object]:
    addr = payload.get("addr", "192.168.40.2")
    return sdr_manager.driver.test_connection(addr)
