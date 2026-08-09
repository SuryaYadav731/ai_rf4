import numpy as np

from preprocessing.window import WindowProcessor

window = WindowProcessor()

iq = np.ones(16)

print("Original")

print(iq)

print()

print("Hamming")

print(
    window.apply_hamming(iq)
)

print()

print("Hann")

print(
    window.apply_hann(iq)
)

print()

print("Blackman")

print(
    window.apply_blackman(iq)
)

import numpy as np
import matplotlib.pyplot as plt

N = 256

plt.figure(figsize=(10,5))

plt.plot(np.hamming(N), label="Hamming")

plt.plot(np.hanning(N), label="Hann")

plt.plot(np.blackman(N), label="Blackman")

plt.title("Window Functions")

plt.legend()

plt.grid()

plt.show()