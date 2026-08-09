import numpy as np

from preprocessing.fft import FFTProcessor

fft = FFTProcessor()

# Dummy IQ Signal
iq = np.random.randn(4096) + 1j*np.random.randn(4096)

spectrum = fft.compute_fft(iq)

fft.plot(spectrum)