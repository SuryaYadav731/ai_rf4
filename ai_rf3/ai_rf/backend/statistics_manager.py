import threading
import time
import psutil
import os
import logging
from backend.state import STATE
from core.shared_queues import IQ_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE, SPECTROGRAM_QUEUE, AI_QUEUE

class StatisticsManager(threading.Thread):
    def __init__(self):
        super().__init__(name="StatisticsManager", daemon=True)
        self.running = True
        self.logger = logging.getLogger("StatisticsManager")
        
        self.last_time = time.perf_counter()
        self.last_siggen_frames = 0
        self.last_receiver_frames = 0
        self.last_fft_frames = 0
        self.last_ws_messages = 0
        
        # Init state counters if not present
        STATE.setdefault("siggen_frames", 0)
        STATE.setdefault("receiver_frames", 0)
        STATE.setdefault("fft_frames", 0)
        STATE.setdefault("ws_messages", 0)
        STATE.setdefault("system_stats", {})

        self.process = psutil.Process(os.getpid())
        psutil.cpu_percent(interval=None) # Initialize CPU percent

    def run(self):
        self.logger.info("Statistics Manager Started")

        while self.running:
            # Wake up exactly every 1000ms
            time.sleep(1.0)

            current_time = time.perf_counter()
            elapsed = current_time - self.last_time
            if elapsed == 0:
                self.last_time = current_time
                continue

            # Read counters — always compute FPS even when paused so UI reflects reality
            siggen_frames = STATE.get("siggen_frames", 0)
            receiver_frames = STATE.get("receiver_frames", 0)
            fft_frames = STATE.get("fft_frames", 0)
            ws_messages = STATE.get("ws_messages", 0)

            # The stream_manager uses STATE["receiver_fps"] as a raw increment counter.
            # Read it here and reset so we get a proper per-second rate.
            rx_frame_counter = STATE.get("receiver_fps", 0)
            rx_fps = rx_frame_counter / elapsed
            STATE["receiver_fps"] = 0  # Reset the counter each second

            # Calculate FPS from legacy counters (demo path)
            siggen_fps = (siggen_frames - self.last_siggen_frames) / elapsed
            receiver_fps_legacy = (receiver_frames - self.last_receiver_frames) / elapsed
            fft_fps = (fft_frames - self.last_fft_frames) / elapsed
            ws_fps = (ws_messages - self.last_ws_messages) / elapsed

            # Use whichever receiver FPS source is non-zero
            final_receiver_fps = rx_fps if rx_fps > 0 else receiver_fps_legacy

            # Update last counters
            self.last_siggen_frames = siggen_frames
            self.last_receiver_frames = receiver_frames
            self.last_fft_frames = fft_frames
            self.last_ws_messages = ws_messages
            self.last_time = current_time

            # CPU / Memory
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory().percent

            queue_sizes = f"{IQ_QUEUE.qsize()}/{SPECTRUM_QUEUE.qsize()}/{WATERFALL_QUEUE.qsize()}/{SPECTROGRAM_QUEUE.qsize()}"

            packet = STATE.get("last_packet")
            peak_freq = getattr(packet, "peak_frequency", 0.0) if packet else 0.0
            peak_power = getattr(packet, "peak_power", 0.0) if packet else 0.0

            # Compute IQ samples/sec from receiver FPS and buffer size
            iq_buffer_size = STATE.get("iq_buffer_size", 0)
            iq_samples_sec = round(final_receiver_fps * iq_buffer_size, 0)

            stats = {
                "signal_generator_fps": round(siggen_fps, 1),
                "receiver_fps": round(final_receiver_fps, 1),
                "fft_fps": round(fft_fps, 1),
                "waterfall_fps": round(fft_fps, 1),
                "spectrogram_fps": round(fft_fps, 1),
                "websocket_fps": round(ws_fps, 1),
                "queue_sizes": queue_sizes,
                "processing_time": round(STATE.get("processing_time_ms", 0.0), 2),
                "dropped_frames": STATE.get("dropped_frames", 0),
                "dropped_iq_buffers": STATE.get("dropped_iq_buffers", 0),
                "rx_overflows": STATE.get("rx_overflows", 0),
                "rx_timeouts": STATE.get("rx_timeouts", 0),
                "iq_samples_per_sec": iq_samples_sec,
                "iq_buffer_size": iq_buffer_size,
                "frame_number": STATE.get("frame_count", 0),
                "peak_frequency": peak_freq,
                "peak_power": peak_power,
                "noise_floor": STATE.get("last_noise_floor", -120.0),
                "cpu_usage": cpu,
                "memory_usage": mem,
                "source": STATE.get("source_name", "Unknown"),
                "mode": STATE.get("mode", "Unknown"),
                "profile": STATE.get("source_profile", "Unknown"),
                "device_status": STATE.get("device_status", "CONNECTED"),
                "connection": "CONNECTED" if STATE.get("connected", True) else "DISCONNECTED",
                "current_amplitude": STATE.get("current_amplitude", 0.0),
                "rx_throughput_mb_s": STATE.get("rx_throughput_mb_s", 0.0),
            }

            STATE["system_stats"] = stats

            self.logger.info(
                "[Stats] FPS | Receiver: %.1f | FFT: %.1f | WS: %.1f | "
                "IQ/sec: %d | Queue: %s | CPU: %.1f%% | Mem: %.1f%%",
                final_receiver_fps, fft_fps, ws_fps,
                int(iq_samples_sec), queue_sizes, cpu, mem,
            )

        self.logger.info("Statistics Manager Stopped")

    def stop(self):
        self.running = False
