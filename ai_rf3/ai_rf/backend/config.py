"""Backend configuration for the RF intelligence platform."""

from __future__ import annotations

import importlib.util
import os
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ROOT_CONFIG_PATH = ROOT_DIR / "config.py"

if ROOT_CONFIG_PATH.exists():
    spec = importlib.util.spec_from_file_location("root_config", ROOT_CONFIG_PATH)
    if spec and spec.loader:
        root_config = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(root_config)
        for attr in (
            "CENTER_FREQUENCY",
            "SAMPLE_RATE",
            "GAIN",
            "SOURCE_TYPE",
            "SOURCE_NAME",
            "USRP_IP",
            "FFT_SIZE",
            "WINDOW_TYPE",
            "SIGNAL_FREQUENCY",
            "SIGNAL_AMPLITUDE",
            "NOISE_POWER",
            "QUEUE_SIZE",
            "THREAD_TIMEOUT",
            "WATERFALL_HISTORY",
            "DB_MIN",
            "DB_MAX",
            "RECORDING_ENABLED",
            "OUTPUT_DIR",
            "SCANNING_PROFILES",
            "DEFAULT_PROFILE",
            "LOG_LEVEL",
        ):
            if hasattr(root_config, attr):
                globals()[attr] = getattr(root_config, attr)


@dataclass(slots=True)
class Settings:
    """Application settings used by the backend services."""

    app_name: str = "AI_RF Backend"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    websocket_prefix: str = "/ws"
    output_dir: str = os.path.join(ROOT_DIR, "outputs")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./ai_rf.db")
    source_type: str = os.getenv("SOURCE_TYPE", SOURCE_TYPE if "SOURCE_TYPE" in globals() else "signal_generator")
    source_name: str = os.getenv("SOURCE_NAME", SOURCE_NAME if "SOURCE_NAME" in globals() else "SignalGenerator")
    usrp_ip: str = os.getenv("USRP_IP", USRP_IP if "USRP_IP" in globals() else "192.168.40.2")


SETTINGS = Settings()
