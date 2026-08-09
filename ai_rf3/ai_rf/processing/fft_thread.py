import logging
import threading
import time
from datetime import datetime
from queue import Empty

import numpy as np

from config import CENTER_FREQUENCY, FFT_SIZE, SAMPLE_RATE, WINDOW_TYPE, SCANNING_PROFILES, DEFAULT_PROFILE
from core.fft_packet import FFTPacket
from core.shared_queues import AI_QUEUE, IQ_QUEUE, SPECTROGRAM_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE
from ai.engine import AIEngine
from backend.state import STATE


class FFTThread(threading.Thread):

    def __init__(
        self,
        fft_size: int = FFT_SIZE,
        sample_rate: float = SAMPLE_RATE,
        center_frequency: float = CENTER_FREQUENCY,
        source: str = "USRP X310",
    ):
        super().__init__(name="FFTThread", daemon=True)

        self.fft_size = int(fft_size)
        self.sample_rate = float(sample_rate)
        self.center_frequency = float(center_frequency)
        self.source = source
        self.window_type = WINDOW_TYPE

        self.running = True
        self.frame_count = 0
        self.error_count = 0
        self.dropped_frames = 0
        
        self.frames_since_last_check = 0
        self.last_fps_time = time.perf_counter()

        self.window = self._build_window()
        self.logger = logging.getLogger("FFTThread")
        self.profile = SCANNING_PROFILES.get(DEFAULT_PROFILE, SCANNING_PROFILES["default"])
        self.detector_pipeline = self.profile.get("detectors", ["unknown"])
        self.ai_engine = AIEngine()
        
        # 1000 frames history as requested
        self.history_size = 1000
        self.waterfall_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
        self.spectrogram_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
        self.max_hold = np.full(self.fft_size, -200.0, dtype=np.float32)

        self.logger.info("FFT Thread Initialized")

    def _build_window(self):
        window_name = str(self.window_type or "hann").lower().replace("-", "_").replace(" ", "_")
        if window_name in {"hamming", "hamming_window"}:
            return np.hamming(self.fft_size)
        if window_name in {"hann", "hanning", "hann_window"}:
            return np.hanning(self.fft_size)
        if window_name in {"blackman", "blackman_window"}:
            return np.blackman(self.fft_size)
        if window_name in {"blackman_harris", "blackman_harris_window"}:
            # Simplified fallback for blackman-harris
            return np.blackman(self.fft_size)
        if window_name in {"flat_top", "flat_top_window"}:
            return np.ones(self.fft_size, dtype=np.float32)
        if window_name in {"kaiser", "kaiser_window"}:
            return np.kaiser(self.fft_size, 3.0)
        return np.hanning(self.fft_size)

    def _validate_iq_block(self, iq_block) -> bool:
        if not isinstance(iq_block, np.ndarray):
            return False
        if iq_block.ndim != 1:
            return False
        if iq_block.size != self.fft_size:
            # Rebuild arrays if fft_size changed dynamically
            if iq_block.size > 0 and (iq_block.size & (iq_block.size - 1) == 0):
                self.fft_size = iq_block.size
                self.window = self._build_window()
                self.waterfall_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
                self.spectrogram_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
                self.max_hold = np.full(self.fft_size, -200.0, dtype=np.float32)
                STATE["fft_size"] = self.fft_size
                return True
            return False
        return True

    def process_fft(self, iq_block) -> FFTPacket:
        start = time.perf_counter()
        
        # Real DSP Pipeline
        # Window -> FFT -> FFT Shift -> Magnitude -> Power -> dB -> Peak Detection
        windowed = iq_block.astype(np.complex64) * self.window
        spectrum = np.fft.fft(windowed)
        spectrum = np.fft.fftshift(spectrum)
        
        magnitude = np.abs(spectrum)
        # Power = Magnitude^2, 10*log10(Power) == 20*log10(Magnitude)
        spectrum_db = 20 * np.log10(magnitude + 1e-12)

        peak_bin = int(np.argmax(spectrum_db))
        peak_frequency = (
            (peak_bin - self.fft_size // 2) * (self.sample_rate / self.fft_size)
            + self.center_frequency
        )

        noise_floor_db = float(np.percentile(spectrum_db, 10))
        average_db = float(np.mean(spectrum_db))
        
        # Ensure history arrays match current size
        if self.max_hold.size != self.fft_size:
            self.max_hold = np.full(self.fft_size, -200.0, dtype=np.float32)
        if self.waterfall_history.shape[1] != self.fft_size:
            self.waterfall_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
        if self.spectrogram_history.shape[1] != self.fft_size:
            self.spectrogram_history = np.zeros((self.history_size, self.fft_size), dtype=np.float32)
            
        self.max_hold = np.maximum(self.max_hold, spectrum_db.astype(np.float32))
        
        # Roll history - oldest falls off, newest at the end
        # Prompt: "Newest row -> Top. Old rows -> Move downward."
        # Roll 1 means shift data down, new data at index 0
        self.waterfall_history = np.roll(self.waterfall_history, 1, axis=0)
        self.waterfall_history[0] = spectrum_db.astype(np.float32)
        
        self.spectrogram_history = np.roll(self.spectrogram_history, 1, axis=0)
        self.spectrogram_history[0] = spectrum_db.astype(np.float32)

        processing_time_ms = (time.perf_counter() - start) * 1000.0

        if self.frame_count % 100 == 0:
            self.logger.info(f"[FFT] Frame {self.frame_count + 1}")

        packet = FFTPacket(
            frame_id=self.frame_count + 1,
            timestamp=datetime.now(),
            source=self.source,
            center_frequency=self.center_frequency,
            sample_rate=self.sample_rate,
            fft_size=self.fft_size,
            spectrum_db=spectrum_db.astype(np.float32),
            peak_bin=peak_bin,
            peak_frequency=float(peak_frequency),
            peak_power=float(spectrum_db[peak_bin]),
            processing_time_ms=processing_time_ms,
        )
        packet.detector_pipeline = self.detector_pipeline
        packet.noise_floor_db = noise_floor_db
        packet.signal_detected = packet.peak_power > noise_floor_db + 6
        packet.detection_score = 0.0
        packet = self.ai_engine.classify(packet)
        
        # Global state updates for API reading
        STATE["last_packet"] = packet
        STATE["last_spectrum"] = spectrum_db.astype(np.float32)
        STATE["last_waterfall"] = spectrum_db.astype(np.float32)
        STATE["last_spectrogram"] = spectrum_db.astype(np.float32)
        STATE["last_waterfall_history"] = self.waterfall_history.astype(np.float32)
        STATE["last_spectrogram_history"] = self.spectrogram_history.astype(np.float32)
        STATE["last_noise_floor"] = noise_floor_db
        STATE["last_average"] = average_db
        STATE["last_max_hold"] = self.max_hold.astype(np.float32)
        STATE["dropped_frames"] = self.dropped_frames
        STATE["frame_count"] = self.frame_count
        STATE["processing_time_ms"] = processing_time_ms
        return packet

    def broadcast(self, packet):
        for queue in (SPECTRUM_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE):
            try:
                # Use non-blocking to prevent locking up thread
                if not queue.full():
                    queue.put_nowait(packet)
                else:
                    self.dropped_frames += 1
            except Exception:
                self.dropped_frames += 1

    def run(self):
        self.logger.info("FFT Thread Started")

        while self.running:
            if not bool(STATE.get("running", True)) or bool(STATE.get("paused", False)):
                time.sleep(0.01)
                self.last_fps_time = time.perf_counter()
                continue
            try:
                iq_block = IQ_QUEUE.get(timeout=0.25)
            except Empty:
                continue

            try:
                if not self._validate_iq_block(iq_block):
                    self.error_count += 1
                    continue

                packet = self.process_fft(iq_block)
                self.broadcast(packet)
                self.frame_count += 1
                STATE["frame_count"] = self.frame_count
                STATE["fft_frames"] = STATE.get("fft_frames", 0) + 1
                    
            except Exception as ex:
                self.error_count += 1
                self.logger.exception("FFT processing failed: %s", ex)

        self.logger.info("FFT Thread Stopped")

    def stop(self):
        self.running = False