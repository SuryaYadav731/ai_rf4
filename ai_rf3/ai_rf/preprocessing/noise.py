"""Noise estimation and reduction helpers."""

from __future__ import annotations

import numpy as np


class NoiseEstimator:
    """Estimate the noise floor from a signal block."""

    def estimate(self, samples: np.ndarray) -> float:
        magnitude = np.abs(np.asarray(samples))
        return float(np.median(magnitude))
