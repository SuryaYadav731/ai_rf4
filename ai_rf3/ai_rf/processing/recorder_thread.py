"""Recorder thread that persists queued IQ and FFT artifacts."""

from __future__ import annotations

import logging
import threading
import time
from queue import Empty

from core.shared_queues import RECORDER_QUEUE
from storage.recorder import Recorder


class RecorderThread(threading.Thread):
    """Persist queued IQ captures and metadata to disk."""

    def __init__(self, recorder: Recorder | None = None):
        super().__init__(name="RecorderThread", daemon=True)
        self.logger = logging.getLogger("RecorderThread")
        self.recorder = recorder or Recorder()
        self.running = True

    def run(self) -> None:
        self.logger.info("Recorder thread started")
        while self.running:
            try:
                iq = RECORDER_QUEUE.get(timeout=0.25)
            except Empty:
                continue
            try:
                self.recorder.save_iq(iq, prefix="capture")
            except Exception as exc:  # pragma: no cover - defensive logging
                self.logger.exception("Recorder failed: %s", exc)
        self.logger.info("Recorder thread stopped")

    def stop(self) -> None:
        self.running = False
