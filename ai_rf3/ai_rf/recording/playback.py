"""Simple playback helper for recorded IQ files."""

from __future__ import annotations

import os

import numpy as np


class IQPlayback:
    """Load a recorded IQ file from disk and return its contents."""

    def __init__(self, path: str) -> None:
        self.path = path

    def load(self) -> np.ndarray:
        if not os.path.exists(self.path):
            raise FileNotFoundError(self.path)
        return np.load(self.path)
