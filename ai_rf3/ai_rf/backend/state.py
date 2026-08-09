"""Shared runtime state for the backend services."""

from __future__ import annotations

from typing import Any

STATE: dict[str, Any] = {
    "running": False,
    "paused": False,
    "threads": [],
    "receiver": None,
    "fft_thread": None,
    "mode": "demo",
    "connection_state": "DEMO_IDLE",
    "source_type": "signal_generator",
    "source_name": "SignalGenerator",
    "usrp_ip": "192.168.40.2",
    "frequency": 433_920_000,
    "sample_rate": 2_000_000,
    "gain": 20,
    "bandwidth": "auto",
    "window_type": "hann",
    "fft_size": 1024,
    "source_profile": "single_tone",
    "recording": False,
    "dataset_mode": False,
    "dataset_label": "Unknown",
    "dataset_interval": 10,
    "frame_count": 0,
    "dropped_frames": 0,
    "last_packet": None,
    "last_spectrum": None,
    "last_waterfall": None,
    "last_spectrogram": None,
    "last_iq": None,
    "last_classifier": None,
    "last_saved": {},
}
