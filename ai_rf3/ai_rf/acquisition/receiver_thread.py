"""
=========================================================
receiver_thread.py

Acquisition stage for the RF intelligence platform.
=========================================================
"""

import logging
import threading
import time

from config import FFT_SIZE, THREAD_TIMEOUT
from core.shared_queues import IQ_QUEUE, RECORDER_QUEUE
from acquisition.iq_source import IQSource
from acquisition.source_manager import SourceManager
from backend.state import STATE


class ReceiverThread(threading.Thread):
    def __init__(self, source=None, source_type=None, source_manager=None):
        super().__init__(name="ReceiverThread", daemon=True)
        self.logger = logging.getLogger("ReceiverThread")
        self.source_type = source_type
        self.source_manager = source_manager or SourceManager(mode=STATE.get("mode", "demo"))
        self.source = source or self.source_manager.get_source()
        self.running = True
        self.frame_id = 0
        self.source_name = getattr(self.source, "name", "Unknown")
        
        self.frames_since_last_check = 0
        self.last_fps_time = time.perf_counter()
        
        self.logger.info("Receiver initialized with %s", self.source_name)

    def set_source(self, source_type=None, source_name=None):
        if source_type in {"signal_generator", "demo"}:
            self.source_manager.set_mode("demo")
            STATE["connection_state"] = "DEMO_IDLE"
        elif source_type in {"usrp_x310", "live"}:
            self.source_manager.set_mode("live")
            STATE["connection_state"] = "LIVE_CONNECTING"
            self.logger.info("[SourceManager] Switching to LIVE")
        self.source = self.source_manager.get_source()
        self.source_type = self.source_manager.source_type
        self.source_name = self.source_manager.source_name
        try:
            self.source.connect()
            if source_type in {"usrp_x310", "live"}:
                STATE["connection_state"] = "LIVE_CONNECTED"
        except Exception as e:
            self.logger.error("Receiver source connect failed: %s", e)
            if source_type in {"usrp_x310", "live"}:
                STATE["connection_state"] = "LIVE_ERROR"
        STATE["source_type"] = self.source_type
        STATE["source_name"] = self.source_name
        self.logger.info("Receiver source updated to %s", self.source_name)
        return self.source

    def run(self):
        self.logger.info("Receiver Thread Started")
        if isinstance(self.source, IQSource):
            self.source.connect()

        while self.running:
            if not bool(STATE.get("running", True)) or bool(STATE.get("paused", False)):
                time.sleep(0.01)
                self.last_fps_time = time.perf_counter()
                continue
                
            if not getattr(self.source, "connected", True):
                if STATE.get("mode") == "live":
                    STATE["connection_state"] = "LIVE_ERROR"
                else:
                    STATE["connection_state"] = "DEMO_IDLE"
                STATE["device_status"] = "ERROR"
                STATE["connected"] = False
                time.sleep(1.0)
                if self.source_type == "usrp_x310":
                    self.logger.info("[USRP] Reconnecting...")
                    STATE["connection_state"] = "LIVE_CONNECTING"
                    try:
                        self.source.connect()
                        STATE["connection_state"] = "LIVE_CONNECTED"
                    except Exception as e:
                        self.logger.error("[USRP] Reconnect failed: %s", e)
                        STATE["connection_state"] = "LIVE_ERROR"
                continue
                
            STATE["device_status"] = "CONNECTED"
            STATE["connected"] = True
            
            if STATE.get("mode") == "live" and STATE.get("connection_state") == "LIVE_CONNECTED":
                STATE["connection_state"] = "LIVE_STREAMING"
                self.logger.info("[Receiver] Started")

                
            try:
                fft_size = int(STATE.get("fft_size", FFT_SIZE))
                iq = self.source.read(fft_size)
                
                STATE["last_iq"] = iq
                STATE["frame_count"] = self.frame_id
                STATE["source_name"] = getattr(self.source, "name", "SignalGenerator")
                STATE["frequency"] = getattr(self.source, "frequency", STATE.get("frequency", 100_000))
                STATE["sample_rate"] = getattr(self.source, "sample_rate", STATE.get("sample_rate", 2_000_000))
                STATE["gain"] = getattr(self.source, "gain", STATE.get("gain", 20))
                
                # Push to processing queues
                try:
                    # Non-blocking push for real-time performance
                    if not IQ_QUEUE.full():
                        IQ_QUEUE.put_nowait(iq)
                except Exception:
                    pass
                    
                try:
                    if not RECORDER_QUEUE.full():
                        RECORDER_QUEUE.put_nowait(iq)
                except Exception:
                    pass
                    
                if self.frame_id == 0:
                    self.logger.info("[Receiver] Frame 1")
                self.frame_id += 1
                STATE["receiver_frames"] = STATE.get("receiver_frames", 0) + 1
                    
            except Exception as ex:
                self.logger.exception("Receiver failed: %s", ex)
                time.sleep(0.001)

        self.logger.info("Receiver Thread Stopped")

    def stop(self):
        self.running = False
        if hasattr(self.source, 'stop'):
            try:
                self.source.stop()
            except Exception as e:
                self.logger.error(f"Error stopping source: {e}")