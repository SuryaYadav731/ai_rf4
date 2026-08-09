"""IQ Processor for routing and initial signal processing."""

import logging
import threading
import time
from backend.state import STATE
from core.shared_queues import IQ_QUEUE, FFT_QUEUE

class IQProcessor:
    """Consumes raw IQ data, applies optional calibrations, and dispatches to downstream engines."""
    
    def __init__(self):
        self.logger = logging.getLogger("IQProcessor")
        self._stop_event = threading.Event()
        self.thread = None

    def start(self):
        self.logger.info("Starting IQ Processor...")
        self._stop_event.clear()
        self.thread = threading.Thread(target=self._process_loop, daemon=True, name="IQProcessor")
        self.thread.start()

    def stop(self):
        self.logger.info("Stopping IQ Processor...")
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=1.0)

    def _process_loop(self):
        frames_processed = 0
        last_log_time = time.time()
        
        while not self._stop_event.is_set():
            if IQ_QUEUE.empty():
                time.sleep(0.005)
                continue
                
            try:
                iq_data = IQ_QUEUE.get_nowait()
                
                # Apply calibrations or basic decimation here if needed
                start_proc = time.time()
                processed_iq = iq_data # Passthrough for now
                latency = time.time() - start_proc
                
                frames_processed += 1
                # Store a 1024-sample snippet for UI Oscilloscope/Constellation
                STATE["last_iq"] = processed_iq[:1024].copy()
                STATE["iq_frames_processed"] = frames_processed
                
                # Dispatch to FFT Engine
                if not FFT_QUEUE.full():
                    FFT_QUEUE.put_nowait(processed_iq)
                    STATE["iq_frames_written"] = STATE.get("iq_frames_written", 0) + 1
                else:
                    STATE["dropped_iq_buffers"] = STATE.get("dropped_iq_buffers", 0) + 1
                    
                # 1-second telemetry logger
                now = time.time()
                if now - last_log_time >= 1.0:
                    self.logger.info(
                        f"IQ Processor Heartbeat | "
                        f"Queue Size: {IQ_QUEUE.qsize()} | "
                        f"Frames Written: {STATE.get('iq_frames_written', 0)} | "
                        f"Frames Read: {frames_processed}"
                    )
                    last_log_time = now
                    
            except Exception as e:
                import traceback
                tb = traceback.format_exc()
                self.logger.error(f"IQ Processor Error:\n{tb}")
                time.sleep(0.01)
