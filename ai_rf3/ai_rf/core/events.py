"""Lightweight event definitions for the RF platform."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class PlatformEvent:
    """Represents a state change or notification emitted by the platform."""

    event_type: str
    timestamp: datetime
    payload: dict[str, Any] | None = None
