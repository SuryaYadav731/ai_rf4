import numpy as np


class Detector:
    name = "base"

    def process(self, packet):
        return packet


class FMDetector(Detector):
    name = "fm"

    def process(self, packet):
        packet.signal_detected = packet.peak_power > -70
        packet.detection_score = float(max(0.0, min(1.0, (packet.peak_power + 100) / 30.0)))
        return packet


class UnknownSignalDetector(Detector):
    name = "unknown"

    def process(self, packet):
        packet.signal_detected = packet.peak_power > -80
        packet.detection_score = float(max(0.0, min(1.0, (packet.peak_power + 90) / 20.0)))
        return packet


class BluetoothDetector(Detector):
    name = "bluetooth"

    def process(self, packet):
        packet.signal_detected = packet.peak_power > -65
        packet.detection_score = 0.7
        return packet


class WiFiDetector(Detector):
    name = "wifi"

    def process(self, packet):
        packet.signal_detected = packet.peak_power > -60
        packet.detection_score = 0.75
        return packet
