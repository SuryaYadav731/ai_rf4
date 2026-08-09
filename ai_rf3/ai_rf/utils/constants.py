"""
=========================================
RF AI Constants
=========================================
"""

# Signal Names
FM = "FM"
WIFI = "WiFi"
BLUETOOTH = "Bluetooth"
DRONE = "Drone"

# List of Classes
SIGNAL_CLASSES = [
    FM,
    WIFI,
    BLUETOOTH,
    DRONE
]

# Number of Classes
NUM_CLASSES = len(SIGNAL_CLASSES)

# Label Mapping
CLASS_TO_INDEX = {
    FM: 0,
    WIFI: 1,
    BLUETOOTH: 2,
    DRONE: 3
}

INDEX_TO_CLASS = {
    0: FM,
    1: WIFI,
    2: BLUETOOTH,
    3: DRONE
}

# File Types
IQ_EXTENSION = ".npy"
IMAGE_EXTENSION = ".png"

# Window Functions
HAMMING = "hamming"
HANN = "hann"
BLACKMAN = "blackman"

# Spectrogram
DEFAULT_COLORMAP = "viridis"