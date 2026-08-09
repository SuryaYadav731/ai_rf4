import numpy as np


class WindowProcessor:

    def __init__(self):

        print("Window Processor Initialized")

    def apply_hamming(self, iq):

        window = np.hamming(len(iq))

        return iq * window

    def apply_hann(self, iq):

        window = np.hanning(len(iq))

        return iq * window

    def apply_blackman(self, iq):

        window = np.blackman(len(iq))

        return iq * window