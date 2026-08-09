"""Central Controller for the SDR DSP Pipeline."""

import logging
from typing import Optional

from backend.state import STATE
from backend.config import SETTINGS
from acquisition.receiver_thread import ReceiverThread
from processing.fft_thread import FFTThread
from backend.statistics_manager import StatisticsManager
from acquisition.source_manager import SourceManager
from backend.live_pipeline_manager import live_pipeline_manager


class SDRPipelineController:
    """Orchestrates the entire SDR DSP Pipeline."""

    def __init__(self):
        self.logger = logging.getLogger("SDRPipelineController")
        self.receiver: Optional[ReceiverThread] = None
        self.fft: Optional[FFTThread] = None
        self.stats: Optional[StatisticsManager] = None
        
        # We hold a reference to the websocket broadcaster to start its tasks
        self.websocket_broadcaster = None 

    def set_websocket_broadcaster(self, broadcaster):
        self.websocket_broadcaster = broadcaster

    def start_pipeline(self):
        print("\n[START]")
        
        # Prevent double start
        if STATE.get("running", False):
            self.logger.info("[Pipeline] Already running")
            return {"status": "already_running"}

        STATE["running"] = True
        STATE["paused"] = False

        mode = STATE.get("mode", SETTINGS.source_type == "usrp_x310" and "live" or "demo")
        
        if mode == "live":
            # Delegate entirely to the LivePipelineManager
            self.logger.info("[Pipeline] LIVE Mode Requested. Tearing down DEMO.")
            self._teardown_demo()
            return live_pipeline_manager.connect_usrp()

        # 1. Initialize Source for DEMO
        print("Creating SignalGenerator")
        source_manager = SourceManager(mode="demo")
        print("OK")
        self.logger.info("[SignalGenerator] Started")
        
        # 2. Re-create threads if they are dead or not created
        if self.receiver is None or not self.receiver.is_alive():
            print("Creating ReceiverThread")
            self.receiver = ReceiverThread(source_type=SETTINGS.source_type, source_manager=source_manager)
            STATE["receiver"] = self.receiver
            print("OK")
            
            print("Starting ReceiverThread")
            self.receiver.start()
            print("OK")
            self.logger.info("[ReceiverThread] Started")

        if self.fft is None or not self.fft.is_alive():
            print("Creating FFTThread")
            self.fft = FFTThread(source=SETTINGS.source_name)
            STATE["fft_thread"] = self.fft
            print("OK")
            
            print("Starting FFTThread")
            self.fft.start()
            print("OK")
            self.logger.info("[FFTThread] Started")

        if self.stats is None or not self.stats.is_alive():
            print("Creating StatisticsManager")
            self.stats = StatisticsManager()
            print("OK")
            
            print("Starting Statistics")
            self.stats.start()
            print("OK")
            self.logger.info("[Statistics] Started")

        # 3. Start Websockets
        if self.websocket_broadcaster:
            print("Creating WebSocketManager")
            # Note: websocket manager is already created at boot, so we just "OK" it.
            print("OK")
            self.websocket_broadcaster.start()
            self.logger.info("[WebSocket] Started")

        print("Pipeline Started Successfully\n")
        self.logger.info("[Pipeline] Started")
        return {"status": "running"}

    def _teardown_demo(self):
        """Destroy demo threads specifically."""
        if self.receiver and getattr(self.receiver, "source_type", "") == "signal_generator":
            self.receiver.stop()
            self.receiver = None
            self.logger.info("[Pipeline] Demo ReceiverThread Destroyed")
        # Ensure we are not running a demo websocket publisher loop on arbitrary data
        # Let the websocket broadcaster live, but it will pull from STATE which will be overwritten by live pipeline

    def stop_pipeline(self):
        self.logger.info("[Pipeline] STOP received")
        STATE["running"] = False
        
        if live_pipeline_manager.state in ("CONNECTED", "STREAMING"):
            live_pipeline_manager.disconnect_usrp()

        if self.receiver:
            self.receiver.stop()
        if self.fft:
            self.fft.stop()
        if self.stats:
            self.stats.stop()
            
        if self.websocket_broadcaster:
            self.websocket_broadcaster.stop()

        return {"status": "stopped", "running": False}

    def pause_pipeline(self):
        self.logger.info("[Pipeline] PAUSE received")
        STATE["paused"] = True
        return {"status": "paused"}

    def resume_pipeline(self):
        self.logger.info("[Pipeline] RESUME received")
        STATE["paused"] = False
        STATE["running"] = True
        return {"status": "resumed"}

    def reset_pipeline(self):
        self.logger.info("[Pipeline] RESET received")
        self.stop_pipeline()
        
        # Clear queues and buffers
        from core.shared_queues import IQ_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE
        for q in (IQ_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE):
            while not q.empty():
                try:
                    q.get_nowait()
                except Exception:
                    pass
                    
        for key in ("last_spectrum", "last_waterfall", "last_spectrogram", "last_waterfall_history", "last_spectrogram_history", "last_packet"):
            STATE[key] = None
            
        return {"status": "reset"}

pipeline_controller = SDRPipelineController()
