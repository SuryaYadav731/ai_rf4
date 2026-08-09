"""
=========================================================
signal_generator.py

Industrial IQ source implementations for AI_RF.
=========================================================
"""

import time
import numpy as np

from config import (
    GAIN,
    NOISE_POWER,
    SAMPLE_RATE,
    SIGNAL_AMPLITUDE,
    SIGNAL_FREQUENCY,
    SOURCE_NAME,
    USRP_IP,
)
from backend.state import STATE


class IQSource:
    """Base interface for all RF acquisition backends."""

    name = "BaseSource"

    def __init__(self):
        self.connected = False
        self.sample_rate = float(SAMPLE_RATE)
        self.frequency = float(SIGNAL_FREQUENCY)
        self.amplitude = float(SIGNAL_AMPLITUDE)
        self.noise_power = float(NOISE_POWER)
        self.gain = float(GAIN)
        self.bandwidth = "auto"
        self.phase = 0.0
        self.last_phase_update = time.perf_counter()
        import logging
        logging.getLogger("SignalGenerator").info("SignalGenerator Started")
        self.mode = "single_tone"

    def connect(self):
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False

    def read(self, num_samples):
        return self.generate(num_samples)

    def generate(self, num_samples):
        raise NotImplementedError


class SignalGeneratorSource(IQSource):
    """Software IQ source for simulation and development."""

    name = "SignalGenerator"

    def __init__(self):
        super().__init__()
        self.connect()

    def set_frequency(self, frequency):
        self.frequency = float(frequency)

    def set_amplitude(self, amplitude):
        self.amplitude = float(amplitude)

    def set_noise_power(self, noise):
        self.noise_power = float(noise)

    def set_sample_rate(self, sample_rate):
        self.sample_rate = float(sample_rate)

    def set_gain(self, gain):
        self.gain = float(gain)

    def set_bandwidth(self, bandwidth):
        self.bandwidth = str(bandwidth)

    def _normalize_profile(self, profile):
        value = str(profile or "").strip().lower().replace(" ", "_").replace("-", "_")
        if value.endswith("_demo"):
            value = value[:-5]
        mapping = {
            "single_tone": "single_tone",
            "single": "single_tone",
            "multiple_tone": "multi_tone",
            "multi_tone": "multi_tone",
            "fm_broadcast": "fm",
            "fm": "fm",
            "am": "am",
            "bluetooth_like": "bluetooth",
            "bluetooth": "bluetooth",
            "wifi_like": "wifi",
            "wifi": "wifi",
            "drone_control_link": "drone",
            "drone": "drone",
            "lora": "lora",
            "ads_b": "adsb",
            "adsb": "adsb",
            "ais": "ais",
            "noise_only": "noise",
            "noise": "noise",
            "unknown_signal": "unknown",
            "unknown": "unknown",
        }
        return mapping.get(value, "single_tone")

    def set_mode(self, mode):
        self.mode = self._normalize_profile(mode)

    def set_profile(self, profile):
        self.set_mode(profile)

    def set_rx_freq(self, frequency):
        self.set_frequency(frequency)

    def set_rx_gain(self, gain):
        self.set_gain(gain)

    def set_rx_rate(self, sample_rate):
        self.set_sample_rate(sample_rate)

    def set_rx_bandwidth(self, bandwidth):
        self.set_bandwidth(bandwidth)

    def _make_noise(self, num_samples):
        # Thermal noise proportional to gain
        power = self.noise_power * (10 ** (self.gain / 20.0))
        noise = np.random.randn(num_samples) + 1j * np.random.randn(num_samples)
        return (np.sqrt(power / 2.0) * noise).astype(np.complex64)

    def generate(self, num_samples):
        """Generates physics-based complex baseband IQ samples."""
        t = (np.arange(num_samples) + self.phase) / self.sample_rate
        mode = self._normalize_profile(self.mode)
        
        # Calculate effective amplitude based on gain (approximate scaling)
        amp = self.amplitude * (10 ** (self.gain / 20.0))

        if mode == "single_tone":
            # Pure unmodulated carrier
            iq = amp * np.exp(2j * np.pi * self.frequency * t)

        elif mode == "multi_tone":
            # 3 distinct tones spaced out
            freqs = [self.frequency, self.frequency + 10e3, self.frequency - 15e3]
            iq = np.zeros(num_samples, dtype=np.complex64)
            for freq in freqs:
                iq += np.exp(2j * np.pi * freq * t)
            iq = amp * (iq / len(freqs))

        elif mode == "fm":
            # FM Broadcast: 75kHz deviation, 1kHz + 19kHz pilot modulation
            deviation = 75_000.0
            mod = np.sin(2 * np.pi * 1_000.0 * t) + 0.1 * np.sin(2 * np.pi * 19_000.0 * t)
            integral_mod = np.cumsum(mod) / self.sample_rate
            iq = amp * np.exp(2j * np.pi * (self.frequency * t + deviation * integral_mod))

        elif mode == "am":
            # AM Broadcast: 1kHz tone modulation
            mod = np.sin(2 * np.pi * 1_000.0 * t)
            envelope = 1.0 + 0.8 * mod # 80% modulation index
            iq = amp * envelope * np.exp(2j * np.pi * self.frequency * t)

        elif mode == "bluetooth":
            # GFSK Frequency hopping simulation
            hop_interval = int(self.sample_rate * 0.000625) # 625us slot
            hops = (np.arange(num_samples) + self.phase) // hop_interval
            hop_offsets = (hops % 79) * 1_000_000.0 # 1MHz channels
            base_carrier = self.frequency - 39_000_000.0 # Shift down for spread
            data_mod = 160_000.0 * np.sin(2 * np.pi * 500_000.0 * t) # Simulating GFSK data
            iq = amp * np.exp(2j * np.pi * (base_carrier + hop_offsets + data_mod) * t)

        elif mode == "wifi":
            # OFDM-like wideband noise burst
            pulse = np.where(np.sin(2 * np.pi * 500.0 * t) > 0.5, 1.0, 0.0)
            baseband_noise = np.random.randn(num_samples) + 1j * np.random.randn(num_samples)
            # Filter baseband noise to ~20MHz bandwidth (simulated by simple multiplication here)
            iq = amp * pulse * baseband_noise * np.exp(2j * np.pi * self.frequency * t)

        elif mode == "drone":
            # FHSS control link telemetry burst
            hop_rate = 200.0 # 200 hops per sec
            hop_idx = ((t * hop_rate) % 50).astype(int)
            hop_freqs = hop_idx * 50_000.0 # 50kHz channels
            iq = amp * np.exp(2j * np.pi * (self.frequency + hop_freqs) * t)

        elif mode == "lora":
            # CSS (Chirp Spread Spectrum)
            bw = 125_000.0
            sf = 7
            symbol_length = (2**sf) / bw
            chirp_rate = bw / symbol_length
            time_in_symbol = t % symbol_length
            inst_freq = self.frequency - (bw/2) + (chirp_rate * time_in_symbol)
            # Add data shifts randomly
            data_shift = np.random.randint(0, 4) * (bw/4)
            iq = amp * np.exp(2j * np.pi * (inst_freq + data_shift) * t)

        elif mode == "adsb":
            # 1090 MHz PPM bursts
            burst_rate = 100.0 # 100 messages per sec
            is_burst = np.where((t * burst_rate) % 1.0 < 0.01, 1.0, 0.0)
            data = np.where(np.sin(2 * np.pi * 2_000_000.0 * t) > 0, 1.0, 0.0)
            iq = amp * is_burst * data * np.exp(2j * np.pi * self.frequency * t)

        elif mode == "ais":
            # Marine AIS GMSK bursts around 162MHz
            burst = np.where((t * 10.0) % 1.0 < 0.2, 1.0, 0.0)
            data_mod = 2_400.0 * np.sin(2 * np.pi * 4_800.0 * t)
            iq = amp * burst * np.exp(2j * np.pi * (self.frequency + data_mod) * t)

        elif mode == "unknown":
            # Complex overlapping signals
            s1 = 0.6 * np.exp(2j * np.pi * self.frequency * t)
            s2 = 0.4 * np.exp(2j * np.pi * (self.frequency + 125_000.0) * t)
            s3 = 0.5 * np.exp(2j * np.pi * (self.frequency - 75_000.0 + 10_000.0 * np.sin(2*np.pi*1e3*t)) * t)
            iq = amp * (s1 + s2 + s3)

        elif mode == "noise":
            iq = np.zeros(num_samples, dtype=np.complex64)

        else:
            iq = amp * np.exp(2j * np.pi * self.frequency * t)

        # Always add thermal noise floor
        iq += self._make_noise(num_samples)

        self.phase += num_samples
        STATE["siggen_frames"] = STATE.get("siggen_frames", 0) + 1
        return iq.astype(np.complex64)


class USRPX310Source(IQSource):
    """NI USRP X310-compatible source adapter using UHD."""

    name = "USRP X310"

    def __init__(self, ip=USRP_IP):
        super().__init__()
        self.ip = ip
        self.connected = False
        self.usrp = None
        self.streamer = None

    def connect(self):
        try:
            import uhd # type: ignore
            self.usrp = uhd.usrp.MultiUSRP(f"addr={self.ip}")
            self.usrp.set_rx_rate(self.sample_rate, 0)
            self.usrp.set_rx_freq(uhd.types.TuneRequest(self.frequency), 0)
            self.usrp.set_rx_gain(self.gain, 0)
            
            st_args = uhd.usrp.StreamArgs("fc32", "sc16")
            st_args.channels = [0]
            self.streamer = self.usrp.get_rx_stream(st_args)
            
            stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
            stream_cmd.stream_now = True
            self.streamer.issue_stream_cmd(stream_cmd)
            self.connected = True
            print("USRP Connected")
        except Exception as e:
            print(f"Failed to connect USRP X310: {e}")
            self.connected = False
        return self.connected
        
    def disconnect(self):
        if self.streamer and self.connected:
            try:
                import uhd
                stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
                self.streamer.issue_stream_cmd(stream_cmd)
                print("USRP Disconnected")
            except Exception:
                pass
        self.connected = False

    def generate(self, num_samples):
        if not self.connected or not self.streamer:
            # Fallback to zeros if not truly connected
            return np.zeros(num_samples, dtype=np.complex64)
            
        iq = np.zeros(num_samples, dtype=np.complex64)
        metadata = uhd.types.RXMetadata() # type: ignore
        try:
            self.streamer.recv(iq, metadata)
        except Exception:
            pass
        return iq

    def set_frequency(self, frequency):
        self.frequency = float(frequency)
        if self.usrp:
            import uhd
            self.usrp.set_rx_freq(uhd.types.TuneRequest(self.frequency), 0)

    def set_sample_rate(self, sample_rate):
        self.sample_rate = float(sample_rate)
        if self.usrp:
            self.usrp.set_rx_rate(self.sample_rate, 0)

    def set_gain(self, gain):
        self.gain = float(gain)
        if self.usrp:
            self.usrp.set_rx_gain(self.gain, 0)


class SignalGenerator(SignalGeneratorSource):
    pass


class USRPX310(USRPX310Source):
    pass