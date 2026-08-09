"""FastAPI entrypoint for the RF intelligence backend."""

from __future__ import annotations

import logging
import os
import sys
import threading
import time
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
from fastapi.middleware.cors import CORSMiddleware

from backend.config import SETTINGS
from backend.state import STATE
from backend.api.routes import register_routes
from backend.api.websocket import register_websocket
from core.logger import configure_logging
from processing.fft_thread import FFTThread
from acquisition.receiver_thread import ReceiverThread
from visualization.spectrum import Spectrum
from visualization.waterfall import Waterfall
from visualization.spectrogram import SpectrogramGenerator
from processing.recorder_thread import RecorderThread
from processing.detector_thread import DetectorThread
from processing.classifier_thread import ClassifierThread
from acquisition.source_manager import SourceManager
from backend.statistics_manager import StatisticsManager

from backend.pipeline_controller import pipeline_controller
from backend.api.websocket import websocket_broadcaster

configure_logging("INFO")
logger = logging.getLogger("backend.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    import asyncio
    main_loop = asyncio.get_running_loop()
    STATE["main_loop"] = main_loop

    # Pass websocket broadcaster to controller so it can start/stop it
    pipeline_controller.set_websocket_broadcaster(websocket_broadcaster)
    STATE["running"] = False

    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    print("\n" + "="*50)
    print("SDR DIAGNOSTICS - STARTUP INFO")
    print(f"Python Executable: {sys.executable}")
    print(f"Conda Environment: {os.environ.get('CONDA_DEFAULT_ENV', 'Unknown')}")
    try:
        import uhd
        print(f"UHD Version: {getattr(uhd, '__version__', 'Unknown')}")
    except Exception:
        print("UHD Version: Import Failed")

    print("Registered REST routes: /api/pipeline/start, /api/sdr/start, /api/system/health, etc.")
    print("Registered WebSocket routes: /ws/fft, /ws/waterfall, /ws/spectrogram, /ws/system, /ws/status, /ws/iq")
    print(f"CORS origins: {', '.join(origins)}")
    print(f"Listening Port: {SETTINGS.port}")
    print(f"FastAPI Event Loop Created | Loop ID: {id(main_loop)} | Thread: {threading.current_thread().name}")
    print("Pipeline status: Awaiting START command")
    print("="*50 + "\n")

    # Start WebSocket broadcaster immediately at boot so the system/status
    # streams are available for telemetry before any pipeline is started.
    logger.info("Starting WebSocket broadcaster at boot...")
    websocket_broadcaster.start()

    # Start StatisticsManager at boot so FPS metrics are always computed.
    from backend.statistics_manager import StatisticsManager
    stats = StatisticsManager()
    stats.start()
    pipeline_controller.stats = stats
    logger.info("StatisticsManager started at boot")

    logger.info("backend started - Awaiting START command")
    yield
    pipeline_controller.stop_pipeline()
    logger.info("backend stopped")


app = FastAPI(title=SETTINGS.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_routes(app)
register_websocket(app)


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host=SETTINGS.host, port=SETTINGS.port, reload=False)
