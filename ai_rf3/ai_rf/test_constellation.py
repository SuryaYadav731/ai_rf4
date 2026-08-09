import numpy as np
import matplotlib.pyplot as plt

sample_rate = 1_000_000

frequency = 100000

duration = 0.002

N = int(sample_rate * duration)

t = np.arange(N) / sample_rate

iq = np.exp(2j*np.pi*frequency*t)

plt.figure(figsize=(6,6))

plt.scatter(
    iq.real,
    iq.imag,
    s=5
)

plt.xlabel("In-phase (I)")
plt.ylabel("Quadrature (Q)")
plt.title("IQ Constellation")

plt.grid()

plt.axis("equal")

plt.show()