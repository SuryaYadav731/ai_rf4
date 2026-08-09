"""Image recorder for FFT, waterfall, and spectrogram output."""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

from config import OUTPUT_DIR


class ImageRecorder:
    """Persist generated plot images to disk."""

    def __init__(self, output_dir: str = OUTPUT_DIR) -> None:
        self.output_dir = output_dir
        os.makedirs(os.path.join(self.output_dir, "fft"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "waterfall"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "spectrogram"), exist_ok=True)

    def save(self, figure: Any, kind: str, prefix: str = "frame") -> str:
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join(self.output_dir, kind, filename)
        figure.savefig(path, dpi=150)
        return path
