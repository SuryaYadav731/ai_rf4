import numpy as np
import matplotlib.pyplot as plt

from preprocessing.signal_generator import SignalGenerator
from preprocessing.window import WindowProcessor

# Parameters
sample_rate = 1_000_000
duration = 0.01
frequency = 300_000

# Generate IQ
generator = SignalGenerator()

iq = generator.generate_tone(
    frequency=frequency,
    sample_rate=sample_rate,
    duration=duration
)

# Apply Window
window = WindowProcessor()

iq = window.apply_hamming(iq)

# FFT
fft = np.fft.fft(iq)

fft = np.fft.fftshift(fft)

# Magnitude
magnitude = np.abs(fft)

# dB
db = 20*np.log10(
    magnitude + 1e-12
)

# Frequency Axis
freq = np.fft.fftfreq(
    len(iq),
    d=1/sample_rate
)

freq = np.fft.fftshift(freq)

# Plot
plt.figure(figsize=(12,5))

plt.plot(
    freq/1000,
    db
)

plt.title("Spectrum Analyzer")

plt.xlabel("Frequency (kHz)")

plt.ylabel("Power (dB)")

plt.grid(True)

plt.show()