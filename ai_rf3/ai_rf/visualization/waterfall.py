import logging
import os
import threading
from queue import Empty

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import FFT_SIZE, WATERFALL_HISTORY
from core.shared_queues import WATERFALL_QUEUE


class Waterfall(threading.Thread):

    def __init__(self, fft_size=FFT_SIZE, history=WATERFALL_HISTORY, queue=None, output_dir="outputs"):
        super().__init__(name="WaterfallVisualizer", daemon=True)
        self.fft_size = fft_size
        self.history = history
        self.queue = queue or WATERFALL_QUEUE
        self.output_dir = output_dir
        self.running = True
        self.buffer = np.zeros((history, fft_size), dtype=np.float32)
        self.logger = logging.getLogger("Waterfall")
        os.makedirs(self.output_dir, exist_ok=True)

    def update(self, packet):
        if packet is None:
            return
        spectrum_db = getattr(packet, "spectrum_db", None)
        if spectrum_db is None:
            return
        row = np.asarray(spectrum_db, dtype=np.float32)
        if row.size != self.fft_size:
            row = np.resize(row, self.fft_size)
        self.buffer = np.roll(self.buffer, -1, axis=0)
        self.buffer[-1] = row

    def save(self):
        fig, ax = plt.subplots(figsize=(10, 6))
        image = ax.imshow(self.buffer, aspect="auto", origin="lower", cmap="jet")
        ax.set_xlabel("Frequency")
        ax.set_ylabel("Time")
        ax.set_title("Waterfall")
        fig.colorbar(image, ax=ax, label="Power (dB)")
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "waterfall.png"), dpi=150)
        plt.close(fig)

    def run(self):
        while self.running:
            try:
                packet = self.queue.get(timeout=0.25)
            except Empty:
                continue
            self.update(packet)
            self.save()

    def plot(self):
        self.save()

    def stop(self):
        self.running = False