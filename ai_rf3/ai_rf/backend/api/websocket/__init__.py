"""WebSocket stream registration for the backend."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import defaultdict
from typing import Dict, List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from backend.state import STATE
from core.shared_queues import AI_QUEUE, IQ_QUEUE, SPECTROGRAM_QUEUE, SPECTRUM_QUEUE, WATERFALL_QUEUE


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = defaultdict(list)
        self.logger = logging.getLogger("WebSocketManager")

    async def connect(self, websocket: WebSocket, stream_type: str):
        await websocket.accept()
        self.active_connections[stream_type].append(websocket)
        self.logger.info(f"WebSocket Connected: {stream_type} (Total: {len(self.active_connections[stream_type])})")

    def disconnect(self, websocket: WebSocket, stream_type: str):
        if websocket in self.active_connections[stream_type]:
            self.active_connections[stream_type].remove(websocket)
            self.logger.info(f"WebSocket Disconnected: {stream_type} (Remaining: {len(self.active_connections[stream_type])})")

    async def broadcast(self, message: dict, stream_type: str):
        if not self.active_connections[stream_type]:
            return
            
        disconnected = []
        for connection in self.active_connections[stream_type]:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
                
        for connection in disconnected:
            self.disconnect(connection, stream_type)
            
        # Count messages for websocket_fps
        if self.active_connections[stream_type]:
            STATE["ws_messages"] = STATE.get("ws_messages", 0) + len(self.active_connections[stream_type])


manager = ConnectionManager()

async def broadcast_loop(stream_type: str, interval: float):
    logger = logging.getLogger(f"BroadcastLoop_{stream_type}")

    # Trace metrics
    messages_sent = 0
    last_trace_time = time.time()

    try:
        while True:
            # Only broadcast when pipeline is actively running OR demo mode is idle
            # Do NOT block forever — check every 0.5s so the loop stays alive
            if not manager.active_connections[stream_type]:
                await asyncio.sleep(0.5)
                continue

            payload = {
                "type": stream_type,
                "timestamp": STATE.get("last_packet").timestamp.isoformat() if getattr(STATE.get("last_packet"), "timestamp", None) else None,
                "center_frequency": getattr(STATE.get("last_packet"), "center_frequency", None),
                "sample_rate": getattr(STATE.get("last_packet"), "sample_rate", None),
                "fft_size": getattr(STATE.get("last_packet"), "fft_size", None),
                "peak_frequency": getattr(STATE.get("last_packet"), "peak_frequency", None),
                "peak_power": getattr(STATE.get("last_packet"), "peak_power", None),
            }

            if stream_type == "system":
                sys_stats = STATE.get("system_stats", {})
                payload = {
                    "type": "system",
                    "mode": STATE.get("mode", "demo").upper(),
                    "state": STATE.get("connection_state", "DEMO_IDLE"),
                    "connection_state": STATE.get("connection_state", "DEMO_IDLE"),
                    "receiver": "RUNNING" if STATE.get("running") else "STOPPED",
                    "source": STATE.get("source_name", "Unknown"),
                    # Use computed FPS from StatisticsManager (not raw counter)
                    "receiver_fps": sys_stats.get("receiver_fps", 0),
                    "iq_samples_per_sec": sys_stats.get("iq_samples_per_sec", 0),
                    "iq_buffer_size": STATE.get("iq_buffer_size", 0),
                    "fft_fps": sys_stats.get("fft_fps", 0),
                    "waterfall_fps": sys_stats.get("waterfall_fps", 0),
                    "spectrogram_fps": sys_stats.get("spectrogram_fps", 0),
                    "websocket_fps": sys_stats.get("websocket_fps", 0),
                    "overflow_count": STATE.get("rx_overflows", 0),
                    "rx_overflows": STATE.get("rx_overflows", 0),
                    "rx_timeouts": STATE.get("rx_timeouts", 0),
                    "dropped_frames": sys_stats.get("dropped_frames", 0),
                    "dropped_iq_buffers": sys_stats.get("dropped_iq_buffers", STATE.get("dropped_iq_buffers", 0)),
                    "cpu": sys_stats.get("cpu_usage", 0),
                    "cpu_usage": sys_stats.get("cpu_usage", 0),
                    "memory": sys_stats.get("memory_usage", 0),
                    "memory_usage": sys_stats.get("memory_usage", 0),
                    "current_amplitude": STATE.get("current_amplitude", 0.0),
                    "rx_throughput_mb_s": STATE.get("rx_throughput_mb_s", 0.0),
                    "queue_sizes": sys_stats.get("queue_sizes", "0/0/0/0"),
                    "frame_count": STATE.get("frame_count", 0),
                    "peak_power": sys_stats.get("peak_power", 0.0),
                    "peak_frequency": sys_stats.get("peak_frequency", 0.0),
                    "noise_floor": sys_stats.get("noise_floor", -120.0),
                    "running": STATE.get("running", False),
                }
            elif stream_type == "fft":
                spectrum = STATE.get("last_spectrum")
                if spectrum is not None:
                    payload["spectrum_db"] = spectrum.tolist() if hasattr(spectrum, "tolist") else list(spectrum)
                max_hold = STATE.get("last_max_hold")
                if max_hold is not None:
                    payload["max_hold"] = max_hold.tolist() if hasattr(max_hold, "tolist") else list(max_hold)
                noise_floor = STATE.get("last_noise_floor")
                if noise_floor is not None:
                    payload["noise_floor"] = noise_floor
                average = STATE.get("last_average")
                if average is not None:
                    payload["average"] = average
            elif stream_type == "spectrum":
                spectrum = STATE.get("last_spectrum")
                if spectrum is not None:
                    payload["spectrum_db"] = spectrum.tolist() if hasattr(spectrum, "tolist") else list(spectrum)
            elif stream_type == "waterfall":
                waterfall = STATE.get("last_waterfall")
                if waterfall is not None:
                    payload["waterfall_row"] = waterfall.tolist() if hasattr(waterfall, "tolist") else list(waterfall)
            elif stream_type == "spectrogram":
                spectrogram = STATE.get("last_spectrogram")
                if spectrogram is not None:
                    payload["spectrogram_frame"] = spectrogram.tolist() if hasattr(spectrogram, "tolist") else list(spectrogram)
            elif stream_type == "iq":
                iq = STATE.get("last_iq")
                if iq is not None:
                    # Convert complex numpy array to list of objects {i, q}
                    try:
                        import numpy as np
                        if isinstance(iq, np.ndarray) and np.iscomplexobj(iq):
                            real = iq.real.astype(float).tolist()
                            imag = iq.imag.astype(float).tolist()
                            # Send interleaved array to save bytes, or array of tuples
                            payload["iq"] = [{"i": r, "q": im} for r, im in zip(real, imag)]
                        else:
                            payload["iq"] = iq.tolist() if hasattr(iq, "tolist") else list(iq)
                    except Exception:
                        payload["iq"] = []
                else:
                    payload["iq"] = []
            elif stream_type == "classifier":
                payload["classifier"] = STATE.get("last_classifier")
            elif stream_type == "status":
                pass # Payload is already the base payload

            if getattr(STATE.get("last_packet"), "frame_id", 0) == 1 and stream_type == "fft":
                logger.info("[WebSocket] Broadcast Frame 1")

            await manager.broadcast(payload, stream_type)
            messages_sent += 1

            # 1-Second Trace Log
            now_time = time.time()
            if now_time - last_trace_time >= 1.0:
                if stream_type in ["iq", "fft", "waterfall", "spectrogram"]:
                    logger.info(f"[WS] {stream_type.upper()} Frames Sent: {messages_sent}")
                messages_sent = 0
                last_trace_time = now_time

            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        logger.info(f"BroadcastLoop_{stream_type} cancelled")
    except Exception as e:
        logger.exception(f"Error in BroadcastLoop_{stream_type}: {e}")

class WebSocketBroadcaster:
    def __init__(self):
        self.tasks = []
        self.logger = logging.getLogger("WebSocketBroadcaster")

    def start(self):
        if self.tasks:
            self.stop()
            
        main_loop = STATE.get("main_loop")
        if not main_loop:
            self.logger.error("Failed to start WebSocket broadcaster: No main_loop in STATE")
            return
            
        import asyncio
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("fft", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("spectrum", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("waterfall", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("spectrogram", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("iq", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("classifier", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("status", 0.05), main_loop))
        self.tasks.append(asyncio.run_coroutine_threadsafe(broadcast_loop("system", 1.0), main_loop))
        self.logger.info("WebSocket tasks started on Main Event Loop")

    def stop(self):
        for task in self.tasks:
            task.cancel()
        self.tasks.clear()
        self.logger.info("WebSocket tasks stopped")

websocket_broadcaster = WebSocketBroadcaster()

def register_websocket(app: FastAPI) -> None:
    """Register the platform's live WebSocket endpoints."""

    async def _handle_ws(websocket: WebSocket, stream_type: str):
        await manager.connect(websocket, stream_type)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            manager.disconnect(websocket, stream_type)
        except asyncio.CancelledError:
            manager.disconnect(websocket, stream_type)

    @app.websocket("/ws/fft")
    async def fft_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "fft")

    @app.websocket("/ws/spectrum")
    async def spectrum_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "spectrum")

    @app.websocket("/ws/waterfall")
    async def waterfall_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "waterfall")

    @app.websocket("/ws/spectrogram")
    async def spectrogram_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "spectrogram")

    @app.websocket("/ws/iq")
    async def iq_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "iq")

    @app.websocket("/ws/classifier")
    async def classifier_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "classifier")

    @app.websocket("/ws/status")
    async def status_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "status")

    @app.websocket("/ws/system")
    async def system_stream(websocket: WebSocket) -> None:
        await _handle_ws(websocket, "system")
