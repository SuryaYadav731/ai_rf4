"""Source manager for switching between demo and live IQ sources."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from acquisition.signal_generator import SignalGeneratorSource, USRPX310Source
from acquisition.iq_source import IQSource
from backend.state import STATE
from config import USRP_IP


@dataclass(slots=True)
class SourceManager:
    """Central component that selects and configures the active IQ source."""

    mode: str = "demo"
    source_name: str = "SignalGenerator"
    source_type: str = "signal_generator"
    source: Optional[IQSource] = None

    def __post_init__(self) -> None:
        self.source = self._create_source()
        STATE["source_type"] = self.source_type
        STATE["source_name"] = self.source_name

    def _create_source(self) -> IQSource:
        if self.mode == "live":
            self.source_type = "usrp_x310"
            self.source_name = "USRP X310"
            source = USRPX310Source(ip=USRP_IP)
        else:
            self.source_type = "signal_generator"
            self.source_name = "SignalGenerator"
            source = SignalGeneratorSource()
        return source

    def set_mode(self, mode: str) -> IQSource:
        self.mode = str(mode or "demo").lower()
        if self.mode == "live":
            self.source = USRPX310Source(ip=USRP_IP)
            self.source_type = "usrp_x310"
            self.source_name = "USRP X310"
        else:
            self.source = SignalGeneratorSource()
            self.source_type = "signal_generator"
            self.source_name = "SignalGenerator"
        STATE["mode"] = self.mode
        STATE["source_type"] = self.source_type
        STATE["source_name"] = self.source_name
        return self.source

    def get_source(self) -> IQSource:
        if self.source is None:
            self.source = self._create_source()
        return self.source

    def configure(self, *, frequency: float | None = None, sample_rate: float | None = None, gain: float | None = None, bandwidth: str | None = None, profile: str | None = None) -> IQSource:
        source = self.get_source()
        if frequency is not None and hasattr(source, "set_frequency"):
            source.set_frequency(frequency)
        if sample_rate is not None and hasattr(source, "set_sample_rate"):
            source.set_sample_rate(sample_rate)
        if gain is not None and hasattr(source, "set_gain"):
            source.set_gain(gain)
        if bandwidth is not None and hasattr(source, "set_bandwidth"):
            source.set_bandwidth(bandwidth)
        if profile is not None and hasattr(source, "set_profile"):
            source.set_profile(profile)
        return source
