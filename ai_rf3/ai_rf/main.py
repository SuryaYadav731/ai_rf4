import logging
import time

from acquisition.receiver_thread import ReceiverThread
from config import CENTER_FREQUENCY, FFT_SIZE, SAMPLE_RATE, SOURCE_NAME, SOURCE_TYPE
from processing.fft_thread import FFTThread
from visualization.spectrogram import SpectrogramGenerator
from visualization.spectrum import Spectrum
from visualization.waterfall import Waterfall
from storage.recorder import Recorder


def run_pipeline(duration_seconds: float = 5.0, source_type=None):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

    receiver = ReceiverThread(source_type=source_type or SOURCE_TYPE)
    fft_thread = FFTThread(
        fft_size=FFT_SIZE,
        sample_rate=SAMPLE_RATE,
        center_frequency=CENTER_FREQUENCY,
        source=SOURCE_NAME,
    )
    spectrum = Spectrum()
    waterfall = Waterfall()
    spectrogram = SpectrogramGenerator()
    recorder = Recorder()

    for component in (spectrum, waterfall, spectrogram, receiver, fft_thread):
        component.start()

    time.sleep(duration_seconds)

    receiver.stop()
    fft_thread.stop()
    spectrum.stop()
    waterfall.stop()
    spectrogram.stop()

    for component in (spectrum, waterfall, spectrogram, receiver, fft_thread):
        component.join(timeout=2)

    logging.info("RF intelligence platform pipeline completed")


if __name__ == "__main__":
    run_pipeline()