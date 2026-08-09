"""Manager for strict state machine control of the LIVE USRP pipeline."""

import logging
import threading
import time
from typing import Any

from backend.state import STATE
from backend.config import SETTINGS
from acquisition.receiver_thread import ReceiverThread
from acquisition.source_manager import SourceManager
from acquisition.usrp_source import USRPX310Source

class LivePipelineManager:
    """Manages explicit SDR state machine for LIVE mode on NI USRP X310."""
    
    def __init__(self):
        self.logger = logging.getLogger("LivePipelineManager")
        # Allowed states: IDLE, CONNECTING, CONNECTED, STREAMING, STOPPING, ERROR
        self.state = "IDLE"
        self.receiver = None

    def _set_state(self, new_state: str):
        self.state = new_state
        STATE["connection_state"] = new_state
        if new_state == "STREAMING":
            STATE["running"] = True
            STATE["paused"] = False

    def test_usrp_connection(self, addr: str = "192.168.40.2") -> dict[str, Any]:
        """Test the connection to the USRP and return hardware metadata."""
        self.logger.info(f"Testing MultiUSRP connection to {addr}...")
        try:
            import uhd # type: ignore
        except ImportError:
            return {"success": False, "error": "UHD library missing"}

        try:
            usrp = uhd.usrp.MultiUSRP(f"addr={addr}")
            metadata = {
                "success": True,
                "motherboard": usrp.get_mboard_name(),
                "rx_channels": usrp.get_rx_num_channels(),
                "tx_channels": usrp.get_tx_num_channels(),
            }
            # Attempt to extract more info without failing
            try:
                metadata["fpga_version"] = usrp.get_usrp_rx_info().get("mboard_id", "Unknown") # Approximation for metadata display
            except Exception:
                pass
            return metadata
        except Exception as e:
            self.logger.error(f"Test connection failed: {e}")
            return {"success": False, "error": str(e)}

    def connect_usrp(self, addr: str = "192.168.40.2") -> dict[str, Any]:
        """Attempt connection to NI USRP X310 and transition states strictly."""
        self.logger.info(f"Initiating LIVE mode connection sequence to {addr}...")
        self._set_state("CONNECTING")
        STATE["mode"] = "live"
        STATE["source_name"] = "NI USRP X310"
        STATE["source_type"] = "usrp_x310"

        try:
            import uhd # type: ignore
        except ImportError:
            self.logger.error("UHD library not found.")
            self._set_state("ERROR")
            return {"success": False, "connected": False, "streaming": False, "error": "UHD library missing"}

        self.logger.info(f"Opening MultiUSRP at {addr}...")
        try:
            # We strictly instantiate USRPX310Source directly. 
            # The USRPX310Source uses MultiUSRP("addr=...") in its connect method.
            source = USRPX310Source(ip=addr)
            
            # Configure hardware
            frequency = float(STATE.get("frequency", 433.92e6))
            sample_rate = float(STATE.get("sample_rate", 2e6))
            gain = float(STATE.get("gain", 20))
            bandwidth = STATE.get("bandwidth", "auto")
            antenna = STATE.get("antenna", "Auto")
            
            source.set_frequency(frequency)
            source.set_sample_rate(sample_rate)
            source.set_gain(gain)
            source.set_bandwidth(bandwidth)
            if antenna != "Auto":
                source.set_antenna(antenna)

            # Connect HW explicitly
            source.connect()
            self._set_state("CONNECTED")
            
            # We can run ReceiverThread directly without SourceManager if it's explicitly Live mode
            self.receiver = ReceiverThread(source=source, source_type="usrp_x310")
            STATE["receiver"] = self.receiver
            
        except Exception as e:
            self.logger.error(f"Failed to create UHD device / stream: {e}")
            self._set_state("ERROR")
            return {"success": False, "connected": False, "streaming": False, "error": str(e)}

        return self.start_stream()

    def disconnect_usrp(self) -> dict[str, Any]:
        self.logger.info("Disconnecting USRP...")
        self.stop_stream()
        if self.receiver:
            if hasattr(self.receiver.source, "stop"):
                self.receiver.source.stop()
            self.receiver = None
        self._set_state("IDLE")
        return {"success": True, "connected": False, "streaming": False}

    def start_stream(self) -> dict[str, Any]:
        if self.state not in ("CONNECTED", "STREAMING"):
            self.logger.error(f"Cannot start stream from state {self.state}")
            return {"success": False, "connected": False, "streaming": False, "error": f"Invalid state: {self.state}"}
            
        if self.receiver and not self.receiver.is_alive():
            self.receiver.start()
            
        self._set_state("STREAMING")
        self.logger.info("Receiving IQ | STREAMING active")
        return {"success": True, "connected": True, "streaming": True}

    def stop_stream(self) -> dict[str, Any]:
        self.logger.info("Stopping USRP stream...")
        self._set_state("STOPPING")
        if self.receiver:
            self.receiver.stop()
        self._set_state("CONNECTED")
        STATE["running"] = False
        return {"success": True, "connected": True, "streaming": False}

    def restart_stream(self) -> dict[str, Any]:
        self.stop_stream()
        time.sleep(0.5)
        return self.start_stream()

live_pipeline_manager = LivePipelineManager()
