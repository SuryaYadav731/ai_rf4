import logging
import os
import threading
from queue import Empty

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import DB_MAX, DB_MIN, FFT_SIZE
from core.shared_queues import SPECTRUM_QUEUE


class Spectrum(threading.Thread):
    def __init__(self, queue=None, output_dir="outputs"):
        super().__init__(name="SpectrumVisualizer", daemon=True)
        self.queue = queue or SPECTRUM_QUEUE
        self.output_dir = output_dir
        self.running = True
        self.fft_size = FFT_SIZE
        self.buffer = np.zeros(self.fft_size, dtype=np.float32)
        self.logger = logging.getLogger("Spectrum")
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
        self.buffer = row

    def save(self):
        x_axis = np.linspace(-self.fft_size / 2, self.fft_size / 2, self.fft_size)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(x_axis, self.buffer, color="tab:blue")
        ax.set_ylim(DB_MIN, DB_MAX)
        ax.set_xlabel("Frequency Bin")
        ax.set_ylabel("Power (dB)")
        ax.set_title("Spectrum")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "spectrum.png"), dpi=150)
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