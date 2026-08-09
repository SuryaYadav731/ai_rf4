"""Signal filtering utilities for RF preprocessing."""

from __future__ import annotations

from typing import Iterable

import numpy as np


class FilterChain:
    """Apply a configurable chain of simple FIR-style filters."""

    def __init__(self, taps: Iterable[float] | None = None):
        self.taps = np.asarray(list(taps or [1.0, 1.0, 1.0]), dtype=np.float64)

    def apply(self, samples: np.ndarray) -> np.ndarray:
        """Convolve samples with the configured taps."""
        return np.convolve(np.asarray(samples), self.taps, mode="same")
