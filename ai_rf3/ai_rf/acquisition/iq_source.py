"""Abstract interface for all IQ acquisition backends."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class IQSource(ABC):
    """Base interface for any IQ source, whether simulated or hardware-backed."""

    name: str = "IQSource"

    def __init__(self) -> None:
        self.connected = False

    def connect(self) -> bool:
        self.connected = True
        return True

    def disconnect(self) -> None:
        self.connected = False

    @abstractmethod
    def read(self, num_samples: int) -> np.ndarray:
        """Read one IQ block of the requested size."""
