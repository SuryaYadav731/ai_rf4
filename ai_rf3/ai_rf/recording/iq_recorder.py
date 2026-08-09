"""IQ recording utilities for the RF platform."""

from __future__ import annotations

import os
from datetime import datetime

import numpy as np

from config import OUTPUT_DIR


class IQRecorder:
    """Persist IQ samples to disk in NumPy format."""

    def __init__(self, output_dir: str = OUTPUT_DIR) -> None:
        self.output_dir = output_dir
        os.makedirs(os.path.join(self.output_dir, "iq"), exist_ok=True)

    def save(self, iq: np.ndarray, prefix: str = "capture") -> str:
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.npy"
        path = os.path.join(self.output_dir, "iq", filename)
        np.save(path, np.asarray(iq))
        return path
