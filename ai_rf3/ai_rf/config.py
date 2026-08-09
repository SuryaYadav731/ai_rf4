"""
=========================================================
AI_RF/config.py

Central configuration for the complete RF intelligence platform.
=========================================================
"""

# ======================================================
# RF ACQUISITION
# ======================================================

CENTER_FREQUENCY = 433.92e6
SAMPLE_RATE = 2e6
GAIN = 20

SOURCE_TYPE = "signal_generator"  # signal_generator | usrp_x310 | iq_file | network
SOURCE_NAME = "SignalGenerator"
USRP_IP = "192.168.40.2"

# Switch to the hardware backend by changing only this value:
# SOURCE_TYPE = "usrp_x310"
# SOURCE_NAME = "USRP X310"

# ======================================================
# DSP / FFT
# ======================================================

FFT_SIZE = 1024
WINDOW_TYPE = "hann"

# ======================================================
# SIGNAL GENERATOR
# ======================================================

SIGNAL_FREQUENCY = 100_000
SIGNAL_AMPLITUDE = 1.0
NOISE_POWER = 0.02

# ======================================================
# THREADING
# ======================================================

QUEUE_SIZE = 200
THREAD_TIMEOUT = 1.0

# ======================================================
# VISUALIZATION
# ======================================================

WATERFALL_HISTORY = 200
DB_MIN = -120
DB_MAX = 10

# ======================================================
# STORAGE / RECORDING
# ======================================================

RECORDING_ENABLED = True
OUTPUT_DIR = "outputs"

# ======================================================
# SCANNING PROFILES
# ======================================================

SCANNING_PROFILES = {
    "default": {
        "name": "General Scan",
        "frequency_range": (88e6, 108e6),
        "sample_rate": 2e6,
        "fft_size": 1024,
        "window_type": "hann",
        "detectors": ["fm", "unknown"],
    },
    "airband": {
        "name": "Airband",
        "frequency_range": (118e6, 137e6),
        "sample_rate": 2e6,
        "fft_size": 1024,
        "window_type": "hann",
        "detectors": ["unknown"],
    },
    "drone": {
        "name": "Drone Bands",
        "frequency_range": (433e6, 915e6),
        "sample_rate": 2e6,
        "fft_size": 1024,
        "window_type": "hann",
        "detectors": ["bluetooth", "wifi", "unknown"],
    },
}

DEFAULT_PROFILE = "default"

# ======================================================
# LOGGING
# ======================================================

LOG_LEVEL = "INFO"