"""
=========================================================
window.py

Window generation utilities for the SDR platform.

Author : Surya Yadav
=========================================================
"""

import numpy as np


class WindowProcessor:
    """
    Creates window coefficients for FFT processing.
    """

    @staticmethod
    def create(window_type: str,
               fft_size: int) -> np.ndarray:
        """
        Create window coefficients.

        Parameters
        ----------
        window_type : str
            hann
            hamming
            blackman
            rectangular

        fft_size : int

        Returns
        -------
        numpy.ndarray
        """

        window_type = window_type.lower()

        if window_type == "hann":
            return np.hanning(fft_size)

        elif window_type == "hamming":
            return np.hamming(fft_size)

        elif window_type == "blackman":
            return np.blackman(fft_size)

        elif window_type == "rectangular":
            return np.ones(fft_size)

        else:
            raise ValueError(
                f"Unsupported window: {window_type}"
            )