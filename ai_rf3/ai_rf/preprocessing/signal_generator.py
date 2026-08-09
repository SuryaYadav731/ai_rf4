"""
=========================================
RF Signal Generator
=========================================
"""

import numpy as np


class SignalGenerator:

    def __init__(self):

        print("Signal Generator Initialized")


    def generate_tone(
        self,
        frequency,
        sample_rate,
        duration
    ):

        # Number of samples
        samples = int(sample_rate * duration)

        # Time vector
        t = np.arange(samples) / sample_rate

        # Complex IQ Signal
        iq = np.exp(
            2j * np.pi * frequency * t
        )

        return iq