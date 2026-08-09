from preprocessing.signal_generator import SignalGenerator

from visualization.spectrogram import SpectrogramGenerator

generator = SignalGenerator()

iq = generator.generate_tone(

frequency=100000,

sample_rate=1000000,

duration=1

)

spec = SpectrogramGenerator()

image = spec.generate(iq)

spec.plot(image)