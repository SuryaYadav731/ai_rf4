"""FFT Engine for generating power spectrum from IQ data."""

import logging
import threading
import time
from queue import Empty
import numpy as np

from backend.state import STATE
from core.fft_packet import FFTPacket
from core.shared_queues import FFT_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE
from datetime import datetime

class FFTEngine:
    """Consumes IQ data and generates FFT spectrums."""
    
    def __init__(self):
        self.logger = logging.getLogger("FFTEngine")
        self._stop_event = threading.Event()
        self.thread = None
        self.frame_count = 0
        self.window = None
        self.fft_size = 1024

    def start(self):
        self.logger.info("Starting FFT Engine...")
        self._stop_event.clear()
        self.thread = threading.Thread(target=self._process_loop, daemon=True, name="FFTEngine")
        self.thread.start()

    def stop(self):
        self.logger.info("Stopping FFT Engine...")
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=1.0)

    def _process_loop(self):
        while not self._stop_event.is_set():
            try:
                iq = FFT_QUEUE.get(timeout=0.1)
            except Empty:
                continue
                
            try:
                if len(iq) != self.fft_size or self.window is None:
                    self.fft_size = len(iq)
                    self.window = np.hanning(self.fft_size)
                # [STAGE 9 TRACE] Only start FFT if IQ is confirmed
                max_amp = np.max(np.abs(iq))
                if max_amp == 0.0:
                    self.logger.warning(f"[STAGE 9 TRACE] Dropping FFT frame: Incoming IQ amplitude is perfectly 0.0. Hardware is not sending data.")
                    continue
                
                # DSP Pipeline
                windowed = iq.astype(np.complex64) * self.window
                spectrum = np.fft.fft(windowed)
                spectrum = np.fft.fftshift(spectrum)
                magnitude = np.abs(spectrum)
                spectrum_db = 20 * np.log10(magnitude + 1e-12)
                
                # Metrics
                peak_bin = int(np.argmax(spectrum_db))
                noise_floor = float(np.percentile(spectrum_db, 10))
                
                # Validation & Rejection
                if np.isnan(spectrum_db).any() or np.isinf(spectrum_db).any():
                    self.logger.warning(f"[STAGE 7 TRACE] Dropping FFT frame: Contains NaN or Inf")
                    continue
                if np.all(spectrum_db == 0):
                    self.logger.warning(f"[STAGE 7 TRACE] Dropping FFT frame: All zeros")
                    continue
                if np.all(spectrum_db <= -119.0):
                    self.logger.warning(f"[STAGE 7 TRACE] Dropping FFT frame: All -120dB (dead receiver)")
                    continue
                
                self.frame_count += 1
                STATE["fft_frames"] = STATE.get("fft_frames", 0) + 1
                
                now_ts = datetime.now()
                
                # 1-second trace logging
                if self.frame_count % int(STATE.get("fft_fps", 30)) == 0 or self.frame_count % 30 == 0:
                    avg_power = np.mean(spectrum_db)
                    self.logger.info(
                        f"[STAGE 7 TRACE] FFT Engine | "
                        f"Frame ID: {self.frame_count} | "
                        f"FFT Size: {self.fft_size} | "
                        f"Peak Frequency: 0.0 Hz | "
                        f"Peak dB: {spectrum_db[peak_bin]:.2f} | "
                        f"Noise Floor: {noise_floor:.2f} | "
                        f"Average Power: {avg_power:.2f} | "
                        f"Maximum Bin: {peak_bin} | "
                        f"Timestamp: {now_ts}"
                    )
                
                # Basic Packet
                packet = FFTPacket(
                    frame_id=self.frame_count,
                    timestamp=now_ts,
                    source="SDR",
                    center_frequency=float(STATE.get("frequency", 433.92e6)),
                    sample_rate=float(STATE.get("sample_rate", 2e6)),
                    fft_size=self.fft_size,
                    spectrum_db=spectrum_db.astype(np.float32),
                    peak_bin=peak_bin,
                    peak_frequency=0.0,
                    peak_power=float(spectrum_db[peak_bin]),
                    processing_time_ms=0.0
                )
                
                STATE["last_packet"] = packet
                STATE["last_spectrum"] = spectrum_db.astype(np.float32)
                
                # Broadcast
                for queue in (WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE):
                    if not queue.full():
                        queue.put_nowait(packet)
                        
            except Exception as e:
                import traceback
                self.logger.error(f"FFT Engine error: {e}\n{traceback.format_exc()}")
                
            # Heartbeat
            import time
            now_time = time.time()
            if not hasattr(self, 'last_log_time'):
                self.last_log_time = now_time
            if now_time - self.last_log_time >= 1.0:
                self.logger.info("FFT Thread Alive")
                self.last_log_time = now_time
