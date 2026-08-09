"""SDR Streaming Manager for handling the continuous receive thread."""

import logging
import threading
import time
import numpy as np

from backend.state import STATE
from core.shared_queues import IQ_QUEUE

class StreamManager:
    """Manages continuous IQ streaming from the UHD driver into the IQ queue."""
    
    def __init__(self, uhd_driver):
        self.logger = logging.getLogger("StreamManager")
        self.driver = uhd_driver
        self.streamer = None
        self.metadata = None
        self.thread = None
        self._stop_event = threading.Event()
        self.recv_buffer = None

    def start_stream(self) -> bool:
        if not self.driver.connected or not self.driver.usrp:
            self.logger.error("Cannot start stream: UHD Driver not connected.")
            return False

        if not self.driver.usrp:
            self.logger.error("No USRP object found")
            return False

        try:
            import uhd
            
            self.logger.info("[STAGE 3 TRACE] Creating RX stream...")
            stream_args = uhd.usrp.StreamArgs("fc32", "sc16")
            stream_args.channels = [0]
            self.streamer = self.driver.usrp.get_rx_stream(stream_args)
            self.metadata = uhd.types.RXMetadata()
            
            self.logger.info("[STAGE 3] RX Stream Created")
            self.logger.info(f"[STAGE 3] CPU Format: fc32")
            self.logger.info(f"[STAGE 3] Wire Format: sc16")
            self.logger.info(f"[STAGE 3] Channels: 0")
            self.logger.info(f"[STAGE 3] Samples Per Buffer: {self.streamer.get_max_num_samps()}")
            
            stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
            stream_cmd.stream_now = True
            self.streamer.issue_stream_cmd(stream_cmd)
            self.logger.info("[STAGE 4] START_CONTINUOUS issued")
            
            self._stop_event.clear()
            self.thread = threading.Thread(target=self._stream_loop, daemon=True, name="RX_Stream")
            self.thread.start()
            return True
        except Exception as e:
            self.logger.error(f"Failed to start stream: {e}")
            return False

    def stop_stream(self):
        self.logger.info("Stopping RX Streamer...")
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=2.0)
            
        if self.driver.connected and self.streamer:
            try:
                import uhd
                stop_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
                self.streamer.issue_stream_cmd(stop_cmd)
            except Exception:
                pass
        self.streamer = None

    def _stream_loop(self):
        import uhd
        self.logger.info("Receiving IQ data...")
        
        # Buffer initialization
        sample_rate = float(STATE.get("sample_rate", 2e6))
        # Process in ~0.05s chunks
        num_samples = int(sample_rate * 0.05)
        if num_samples <= 0:
            num_samples = 100000
            
        self.recv_buffer = np.zeros(num_samples, dtype=np.complex64)
        last_log_time = time.time()
        dropped_packets = 0
        total_samples_recv = 0
        
        while not self._stop_event.is_set():
            if not self.driver.connected or not self.streamer:
                break
                
            try:
                # IMPORTANT: Added explicit timeout to prevent blocking on failure
                num_rx = self.streamer.recv(self.recv_buffer, self.metadata, 1.0)
                
                if self.metadata.error_code == uhd.types.RXMetadataErrorCode.overflow:
                    STATE["rx_overflows"] = STATE.get("rx_overflows", 0) + 1

                if num_rx == 0:
                    self.logger.warning("[STAGE 5] recv() returned 0 samples — possible timeout or hardware issue")

                if self.metadata.error_code == uhd.types.RXMetadataErrorCode.timeout:
                    dropped_packets += 1
                    STATE["rx_timeouts"] = STATE.get("rx_timeouts", 0) + 1
                    self.logger.error(f"[STAGE 5] RX TIMEOUT | Total timeouts: {dropped_packets}")
                elif self.metadata.error_code != uhd.types.RXMetadataErrorCode.none:
                    self.logger.error(f"[STAGE 5] UHD METADATA ERROR: {self.metadata.error_code}")
                    
                if num_rx > 0:
                    total_samples_recv += num_rx
                    data = self.recv_buffer[:num_rx].copy()

                    # Increment the raw frame counter — StatisticsManager resets it each second
                    # to compute a true per-second FPS rate.
                    STATE["receiver_fps"] = STATE.get("receiver_fps", 0) + 1
                    STATE["receiver_frames"] = STATE.get("receiver_frames", 0) + 1
                    
                    # Fast path: only sample the first 100 points for metrics to prevent CPU bottleneck and overflows
                    iq_view = data[:100]
                    if len(iq_view) > 0:
                        avg_amp = np.mean(np.abs(iq_view))
                        max_amp = np.max(np.abs(iq_view))
                        min_amp = np.min(np.abs(iq_view))
                    else:
                        avg_amp = max_amp = min_amp = 0.0
                    
                    # Update global STATE so WebSockets can read it
                    STATE["current_amplitude"] = float(avg_amp)
                    STATE["iq_buffer_size"] = num_rx
                    STATE["rx_throughput_mb_s"] = float(num_rx * 8 / 1024 / 1024) * STATE.get("receiver_fps", 30) # approx
                    
                    # Print every frame (Stage 5)
                    self.logger.info(
                        f"[STAGE 5]\n"
                        f"Frame Number: {STATE.get('receiver_fps', 0)}\n"
                        f"Samples Received: {num_rx}\n"
                        f"Metadata Error: {self.metadata.error_code}\n"
                        f"Overflow: {STATE.get('rx_overflows', 0)}\n"
                        f"Timeout: {dropped_packets}\n"
                        f"Average Amplitude: {avg_amp:.4f}\n"
                        f"Maximum Amplitude: {max_amp:.4f}\n"
                        f"Minimum Amplitude: {min_amp:.4f}"
                    )

                    # Push to shared queue for IQ processor
                    if not IQ_QUEUE.full():
                        IQ_QUEUE.put(data)
                
                # 1-second telemetry logger
                now = time.time()
                if now - last_log_time >= 1.0:
                    self.logger.info("Receive Thread Alive")
                    last_log_time = now
                        
            except Exception as e:
                import traceback
                self.logger.error(f"Stream error:\n{traceback.format_exc()}")
                self._stop_event.set()
                break
