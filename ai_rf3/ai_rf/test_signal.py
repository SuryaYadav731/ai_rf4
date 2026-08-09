from preprocessing.signal_generator import SignalGenerator

generator = SignalGenerator()

iq = generator.generate_tone(

    frequency=100000,

    sample_rate=1000000,

    duration=0.01

)

print(iq)

print(iq.shape)