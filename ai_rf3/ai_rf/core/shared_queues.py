"""
=========================================================
shared_queues.py

Shared communication queues for the SDR platform.

Every processing thread imports queues from this file.

Author : Surya Yadav
=========================================================
"""

from queue import Queue

from config import QUEUE_SIZE

# ======================================================
# Receiver -> FFT
# ======================================================

IQ_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# IQ Processor -> FFT
# ======================================================

FFT_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# FFT -> Spectrum
# ======================================================

SPECTRUM_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# FFT -> Waterfall
# ======================================================

WATERFALL_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# FFT -> Recorder
# ======================================================

RECORDER_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# FFT -> Spectrogram
# ======================================================

SPECTROGRAM_QUEUE = Queue(maxsize=QUEUE_SIZE)

# ======================================================
# FFT -> AI
# ======================================================

AI_QUEUE = Queue(maxsize=QUEUE_SIZE)