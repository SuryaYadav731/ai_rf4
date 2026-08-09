import logging
import os
import threading
from queue import Empty

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import FFT_SIZE, WATERFALL_HISTORY
from core.shared_queues import SPECTROGRAM_QUEUE


class SpectrogramGenerator(threading.Thread):

    def __init__(self, fft_size=FFT_SIZE, overlap=FFT_SIZE // 2, queue=None, output_dir="outputs"):
        super().__init__(name="SpectrogramVisualizer", daemon=True)
        self.fft_size = fft_size
        self.overlap = overlap
        self.queue = queue or SPECTROGRAM_QUEUE
        self.output_dir = output_dir
        self.running = True
        self.history = WATERFALL_HISTORY
        self.buffer = np.zeros((self.history, self.fft_size), dtype=np.float32)
        self.logger = logging.getLogger("SpectrogramGenerator")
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

    def generate(self, iq, fft_size=1024, overlap=512):
        rows = []
        step = fft_size - overlap

        for i in range(0, len(iq) - fft_size, step):
            chunk = iq[i:i + fft_size]
            chunk = chunk * np.hamming(fft_size)
            fft = np.fft.fft(chunk)
            fft = np.fft.fftshift(fft)
            mag = np.abs(fft)
            db = 20 * np.log10(mag + 1e-12)
            rows.append(db)

        return np.array(rows)

    def save(self):
        fig, ax = plt.subplots(figsize=(10, 6))
        image = ax.imshow(self.buffer, aspect="auto", origin="lower", cmap="jet")
        ax.set_xlabel("Frequency Bin")
        ax.set_ylabel("Time")
        ax.set_title("Spectrogram")
        fig.colorbar(image, ax=ax, label="Power (dB)")
        fig.tight_layout()
        fig.savefig(os.path.join(self.output_dir, "spectrogram.png"), dpi=150)
        plt.close(fig)

    def run(self):
        while self.running:
            try:
                packet = self.queue.get(timeout=0.25)
            except Empty:
                continue
            self.update(packet)
            self.save()

    def plot(self, spec=None):
        if spec is not None:
            self.buffer = np.asarray(spec, dtype=np.float32)
        self.save()

    def stop(self):
        self.running = False