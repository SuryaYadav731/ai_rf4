"""Automatic gain control utilities."""

from __future__ import annotations

import numpy as np


class AGC:
    """Simple automatic gain control implementation."""

    def __init__(self, target_rms: float = 0.5):
        self.target_rms = target_rms

    def apply(self, samples: np.ndarray) -> np.ndarray:
        samples = np.asarray(samples, dtype=np.complex64)
        rms = np.sqrt(np.mean(np.abs(samples) ** 2))
        if rms == 0:
            return samples
        gain = self.target_rms / rms
        return samples * gain
