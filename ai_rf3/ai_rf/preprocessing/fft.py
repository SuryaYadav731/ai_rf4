"""
=========================================================
fft.py

Industrial FFT processing module.

Author : Surya Yadav
=========================================================
"""

from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class FFTResult:
    """
    Stores FFT processing results.
    """

    fft_complex: np.ndarray
    magnitude: np.ndarray
    spectrum_db: np.ndarray

    peak_bin: int
    peak_power: float


class FFTProcessor:
    """
    FFT DSP Engine.
    """

    @staticmethod
    def process(
        iq_samples: np.ndarray,
        window: np.ndarray,
    ) -> FFTResult:

        windowed = iq_samples * window
        fft = np.fft.fft(windowed)
        fft = np.fft.fftshift(fft)
        magnitude = np.abs(fft)

        epsilon = 1e-12
        spectrum_db = 20 * np.log10(magnitude + epsilon)
        peak_bin = int(np.argmax(spectrum_db))
        peak_power = float(spectrum_db[peak_bin])

        return FFTResult(
            fft_complex=fft,
            magnitude=magnitude,
            spectrum_db=spectrum_db,
            peak_bin=peak_bin,
            peak_power=peak_power,
        )

    @staticmethod
    def compute_fft(
        iq_samples: np.ndarray,
        window: np.ndarray | None = None,
    ) -> FFTResult:
        """Compatibility wrapper used by the existing test suite."""

        if window is None:
            window = np.ones(len(iq_samples), dtype=np.float32)

        return FFTProcessor.process(iq_samples, window)

    @staticmethod
    def plot(result: FFTResult):
        """Render a simple spectrum plot for compatibility with older scripts."""

        import matplotlib.pyplot as plt

        plt.figure(figsize=(10, 4))
        plt.plot(result.spectrum_db)
        plt.xlabel("Frequency Bin")
        plt.ylabel("Power (dB)")
        plt.title("FFT Spectrum")
        plt.grid(True, alpha=0.3)
        plt.show()