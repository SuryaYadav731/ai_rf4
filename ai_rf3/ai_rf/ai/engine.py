import logging
from processing.detectors import FMDetector, BluetoothDetector, WiFiDetector, UnknownSignalDetector


class AIEngine:
    def __init__(self, detectors=None):
        self.logger = logging.getLogger("AIEngine")
        self.detectors = detectors or [FMDetector(), BluetoothDetector(), WiFiDetector(), UnknownSignalDetector()]

    def classify(self, packet):
        for detector in self.detectors:
            if detector.name in getattr(packet, "detector_pipeline", []):
                packet = detector.process(packet)
        if not getattr(packet, "signal_detected", False):
            packet.signal_detected = False
            packet.detection_score = 0.0
        return packet
