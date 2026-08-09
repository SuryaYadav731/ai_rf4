"""DC offset removal helpers."""

from __future__ import annotations

import numpy as np


class DCRemoval:
    """Remove the mean complex offset from IQ samples."""

    def apply(self, samples: np.ndarray) -> np.ndarray:
        samples = np.asarray(samples, dtype=np.complex64)
        return samples - np.mean(samples)
