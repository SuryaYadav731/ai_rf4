import logging
import os
from datetime import datetime

import numpy as np

from config import OUTPUT_DIR, RECORDING_ENABLED
from core.shared_queues import RECORDER_QUEUE


class Recorder:
    def __init__(self, output_dir=OUTPUT_DIR, enabled=RECORDING_ENABLED):
        self.output_dir = output_dir
        self.enabled = enabled
        self.logger = logging.getLogger("Recorder")
        os.makedirs(os.path.join(self.output_dir, "iq"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "fft"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "waterfall"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "spectrogram"), exist_ok=True)

    def save_iq(self, iq, prefix="capture"):
        if not self.enabled:
            return None
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.npy"
        path = os.path.join(self.output_dir, "iq", filename)
        np.save(path, np.asarray(iq))
        return path

    def save_image(self, image, kind, prefix="frame"):
        if not self.enabled:
            return None
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join(self.output_dir, kind, filename)
        image.savefig(path)
        return path
