"""Signal detector thread for lightweight RF detection."""

from __future__ import annotations

import logging
import threading
from queue import Empty

from core.shared_queues import AI_QUEUE


class DetectorThread(threading.Thread):
    """Consume FFT packets and mark them as detected or not."""

    def __init__(self):
        super().__init__(name="DetectorThread", daemon=True)
        self.logger = logging.getLogger("DetectorThread")
        self.running = True

    def run(self) -> None:
        self.logger.info("Detector thread started")
        while self.running:
            try:
                packet = AI_QUEUE.get(timeout=0.25)
            except Empty:
                continue
            if getattr(packet, "peak_power", 0.0) > -70:
                packet.signal_detected = True
                packet.detection_score = 0.8
            self.logger.debug("Detection result: %s", packet.signal_detected)
        self.logger.info("Detector thread stopped")

    def stop(self) -> None:
        self.running = False
