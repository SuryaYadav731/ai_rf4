"""SDR Manager - Orchestrates the UHD hardware and processing engines."""

import logging
from typing import Any, Dict

from backend.state import STATE
from backend.sdr.uhd_driver import UHDDriver
from backend.sdr.stream_manager import StreamManager
from backend.sdr.iq_processor import IQProcessor
from backend.sdr.fft_engine import FFTEngine
from backend.sdr.waterfall_engine import WaterfallEngine
from backend.sdr.spectrogram_engine import SpectrogramEngine
from backend.sdr.websocket_manager import WebSocketManager

class SDRManager:
    """Central orchestrator for the SDR subsystem."""
    
    def __init__(self):
        self.logger = logging.getLogger("SDRManager")
        self.driver = UHDDriver()
        self.stream_manager = StreamManager(self.driver)
        self.iq_processor = IQProcessor()
        self.fft_engine = FFTEngine()
        self.waterfall_engine = WaterfallEngine()
        self.spectrogram_engine = SpectrogramEngine()
        self.websocket_manager = WebSocketManager()
        self.state = "OFFLINE"

    def _set_state(self, new_state: str):
        self.logger.info(f"SDR State Transition: {self.state} -> {new_state}")
        self.state = new_state
        STATE["connection_state"] = f"LIVE_{new_state}"
        STATE["running"] = (new_state == "STREAMING" or new_state == "RUNNING")
        if new_state == "STREAMING":
            STATE["paused"] = False

    def connect(self, addr: str) -> Dict[str, Any]:
        self.logger.info("ENTER API: Connect")
        self._set_state("CONNECTING")
        STATE["mode"] = "live"
        STATE["source_name"] = "NI USRP X310"
        STATE["source_type"] = "usrp_x310"

        self.logger.info("Validate Request -> OK")
        self.logger.info("Load SDR Manager -> OK")
        self.logger.info("Create UHD Driver -> Executing...")
        
        result = self.driver.connect(addr)
        if result.get("success"):
            self.logger.info("Create MultiUSRP -> SUCCESS")
            self._set_state("CONNECTED")
        else:
            self.logger.error("Create MultiUSRP -> FAILED")
            self._set_state("ERROR")
        return result

    def disconnect(self) -> Dict[str, Any]:
        self.stop()
        self.driver.disconnect()
        self._set_state("OFFLINE")
        return {"success": True}

    def configure(self, freq: float, rate: float, gain: float, bandwidth: str, antenna: str) -> bool:
        if self.state not in ["CONNECTED", "CONFIGURING", "STREAMING", "RUNNING"]:
            self.logger.error("Cannot configure while not connected.")
            return False
            
        self._set_state("CONFIGURING")
        success = self.driver.configure(freq, rate, gain, bandwidth, antenna)
        
        if success:
            STATE["frequency"] = freq
            STATE["sample_rate"] = rate
            STATE["gain"] = gain
            STATE["bandwidth"] = bandwidth
            STATE["antenna"] = antenna
            
            if self.stream_manager.thread and self.stream_manager.thread.is_alive():
                self._set_state("STREAMING")
            else:
                self._set_state("CONNECTED")
        else:
            self._set_state("ERROR")
            
        return success

    def start(self) -> Dict[str, Any]:
        self.logger.info("ENTER API: Start Pipeline")
        if self.state not in ["CONNECTED", "CONFIGURING", "STREAMING"]:
            self.logger.error(f"Validate Request -> FAILED (Invalid state: {self.state})")
            return {"success": False, "error": f"Invalid state for start: {self.state}"}
            
        self.logger.info("Validate Request -> OK")
        self.logger.info("Starting SDR Pipeline Processors...")
        self.iq_processor.start()
        self.fft_engine.start()
        self.waterfall_engine.start()
        self.spectrogram_engine.start()
        self.websocket_manager.start()
        
        self.logger.info("Create RX Stream -> Executing...")
        success = self.stream_manager.start_stream()
        if success:
            self.logger.info("Create RX Stream -> SUCCESS")
            self._set_state("STREAMING")
            return {"success": True}
        else:
            self.logger.error("Create RX Stream -> FAILED")
            self._set_state("ERROR")
            return {"success": False, "error": "Failed to start RX Streamer"}

    def stop(self) -> Dict[str, Any]:
        self.logger.info("Stopping SDR Pipeline...")
        self.stream_manager.stop_stream()
        self.iq_processor.stop()
        self.fft_engine.stop()
        self.waterfall_engine.stop()
        self.spectrogram_engine.stop()
        # Note: we might leave websocket running for demo fallback, or stop it.
        # self.websocket_manager.stop() 
        
        if self.driver.connected:
            self._set_state("CONNECTED")
        else:
            self._set_state("OFFLINE")
        return {"success": True}

    def get_status(self) -> Dict[str, Any]:
        return {
            "state": self.state,
            "connected": self.driver.connected,
            "sdr_connected": self.driver.connected,
            "ip_addr": self.driver.ip_addr,
            "streaming": self.state in ["STREAMING", "RUNNING"],
            "rx_stream_active": (
                self.stream_manager.thread is not None
                and self.stream_manager.thread.is_alive()
            ),
        }

sdr_manager = SDRManager()
