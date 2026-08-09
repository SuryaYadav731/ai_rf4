"""Classifier thread placeholder for AI inference."""

from __future__ import annotations

import logging
import threading
from queue import Empty

from core.shared_queues import AI_QUEUE


class ClassifierThread(threading.Thread):
    """Simple inference thread that stamps packets with a default classification."""

    def __init__(self):
        super().__init__(name="ClassifierThread", daemon=True)
        self.logger = logging.getLogger("ClassifierThread")
        self.running = True

    def run(self) -> None:
        self.logger.info("Classifier thread started")
        while self.running:
            try:
                packet = AI_QUEUE.get(timeout=0.25)
            except Empty:
                continue
            packet.detection_score = max(packet.detection_score, 0.5)
            self.logger.debug("Classification complete for frame %s", packet.frame_id)
        self.logger.info("Classifier thread stopped")

    def stop(self) -> None:
        self.running = False
