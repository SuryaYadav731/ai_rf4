"""
=========================================================
fft_packet.py

Standard FFT packet shared across the SDR platform.

Every processing thread exchanges FFTPacket objects.

Author : Surya Yadav
=========================================================
"""

from dataclasses import dataclass, field
from datetime import datetime

import numpy as np


@dataclass(slots=True)
class FFTPacket:
    """
    Represents one processed FFT frame.
    """

    # --------------------------------------------------
    # Packet Information
    # --------------------------------------------------

    frame_id: int

    timestamp: datetime

    source: str

    # --------------------------------------------------
    # SDR Configuration
    # --------------------------------------------------

    center_frequency: float

    sample_rate: float

    fft_size: int

    # --------------------------------------------------
    # FFT Output
    # --------------------------------------------------

    spectrum_db: np.ndarray

    # --------------------------------------------------
    # Peak Information
    # --------------------------------------------------

    peak_bin: int

    peak_frequency: float

    peak_power: float

    # --------------------------------------------------
    # Intelligence Metadata
    # --------------------------------------------------

    noise_floor_db: float = 0.0
    signal_detected: bool = False
    detection_score: float = 0.0
    detector_pipeline: list[str] = field(default_factory=list)

    # --------------------------------------------------
    # Performance
    # --------------------------------------------------

    processing_time_ms: float = 0.0