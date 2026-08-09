"""WebSocket Manager for broadcasting SDR data."""

import logging
from backend.api.websocket import websocket_broadcaster

class WebSocketManager:
    """Wrapper around the system WebSocket broadcaster for the SDR state machine."""
    
    def __init__(self):
        self.logger = logging.getLogger("WebSocketManager")
        self.broadcaster = websocket_broadcaster
        self.running = False

    def start(self):
        if not self.running:
            self.logger.info("Starting WebSocket Broadcaster...")
            self.broadcaster.start()
            self.running = True

    def stop(self):
        if self.running:
            self.logger.info("Stopping WebSocket Broadcaster...")
            self.broadcaster.stop()
            self.running = False
