"""Waterfall Engine for 2D time-frequency history."""

import logging
import threading
from queue import Empty
import numpy as np
from backend.state import STATE
from core.shared_queues import WATERFALL_QUEUE

class WaterfallEngine:
    def __init__(self):
        self.logger = logging.getLogger("WaterfallEngine")
        self._stop_event = threading.Event()
        self.thread = None
        self.history_size = 1000
        self.history = None
        self.fft_size = 1024

    def start(self):
        self.logger.info("Starting Waterfall Engine...")
        self._stop_event.clear()
        self.history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
        self.thread = threading.Thread(target=self._process_loop, daemon=True, name="WaterfallEngine")
        self.thread.start()

    def stop(self):
        self.logger.info("Stopping Waterfall Engine...")
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=1.0)

    def _process_loop(self):
        while not self._stop_event.is_set():
            try:
                packet = WATERFALL_QUEUE.get(timeout=0.1)
            except Empty:
                continue
                
            try:
                if len(packet.spectrum_db) != self.fft_size:
                    self.fft_size = len(packet.spectrum_db)
                    self.history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
                    
                self.history = np.roll(self.history, 1, axis=0)
                self.history[0] = packet.spectrum_db
                STATE["last_waterfall_history"] = self.history.astype(np.float32)
                STATE["last_waterfall"] = packet.spectrum_db.astype(np.float32)
                
                # Trace log
                if packet.frame_id % 30 == 0:
                    self.logger.info(
                        f"[STAGE 8 TRACE] Waterfall Engine | "
                        f"Waterfall frame number: {packet.frame_id} | "
                        f"Width: {self.fft_size} | "
                        f"Height: {self.history_size} | "
                        f"Queue depth: {WATERFALL_QUEUE.qsize()}"
                    )
            except Exception as e:
                self.logger.error(f"Waterfall Engine error: {e}")
