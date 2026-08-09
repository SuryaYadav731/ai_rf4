import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from preprocessing.signal_generator import SignalGenerator


class RealTimeWaterfall:

    def __init__(self,
                 fft_size=1024,
                 history=200,
                 sample_rate=1_000_000):

        self.fft_size = fft_size
        self.history = history
        self.sample_rate = sample_rate

        # Dummy Signal Generator
        self.generator = SignalGenerator()

        # Waterfall Buffer
        self.buffer = np.zeros((history, fft_size))

        # Initial Frequency
        self.frequency = 50000

        # Figure
        self.fig, self.ax = plt.subplots(figsize=(12, 6))

        self.image = self.ax.imshow(
            self.buffer,
            aspect="auto",
            origin="lower",
            cmap="jet",
            interpolation="nearest",
            animated=True
        )

        self.ax.set_title("Real-Time Waterfall")
        self.ax.set_xlabel("Frequency Bin")
        self.ax.set_ylabel("Time")

        plt.colorbar(self.image,
                     ax=self.ax,
                     label="Power (dB)")


    ##################################################
    # Generate One FFT Frame
    ##################################################

    def get_fft(self):

        iq = self.generator.generate_tone(

            frequency=self.frequency,

            sample_rate=self.sample_rate,

            duration=self.fft_size / self.sample_rate

        )

        # Window
        iq = iq * np.hamming(len(iq))

        # FFT
        fft = np.fft.fft(iq)

        fft = np.fft.fftshift(fft)

        # Magnitude
        mag = np.abs(fft)

        # dB
        db = 20 * np.log10(mag + 1e-12)

        return db


    ##################################################
    # Update Function
    ##################################################

    def update(self, frame):

        fft_row = self.get_fft()

        # Scroll Waterfall
        self.buffer = np.roll(

            self.buffer,

            -1,

            axis=0

        )

        # Last Row
        self.buffer[-1] = fft_row

        # Update Image
        self.image.set_array(self.buffer)

        # Change Frequency
        self.frequency += 5000

        if self.frequency > 400000:

            self.frequency = 50000

        return [self.image]


    ##################################################
    # Run Animation
    ##################################################

    def run(self):

        self.animation = FuncAnimation(

            self.fig,

            self.update,

            interval=50,

            blit=True,

            cache_frame_data=False

        )

        plt.show()