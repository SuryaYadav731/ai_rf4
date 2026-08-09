import numpy as np
import matplotlib.pyplot as plt

sample_rate = 1_000_000
duration = 0.01
frequency = 100_000

N = int(sample_rate * duration)

t = np.arange(N) / sample_rate

iq = np.exp(2j * np.pi * frequency * t)

fft = np.fft.fft(iq)
fft = np.fft.fftshift(fft)

freq = np.fft.fftfreq(N, d=1/sample_rate)
freq = np.fft.fftshift(freq)

magnitude = np.abs(fft)
db = 20 * np.log10(magnitude + 1e-12)

plt.figure(figsize=(12,5))
plt.plot(freq / 1000, db)

plt.title("100 kHz Test Signal")
plt.xlabel("Frequency (kHz)")
plt.ylabel("Magnitude (dB)")
plt.grid(True)

plt.show()