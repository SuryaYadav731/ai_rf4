"""NI USRP X310 acquisition adapter."""

from __future__ import annotations

import numpy as np

from acquisition.iq_source import IQSource
from config import SAMPLE_RATE, SIGNAL_FREQUENCY, SIGNAL_AMPLITUDE, NOISE_POWER, USRP_IP


class USRPX310Source(IQSource):
    """Hardware adapter for NI USRP X310 using the UHD python API."""

    name = "USRP X310"

    def __init__(self, ip: str = USRP_IP) -> None:
        super().__init__()
        self.ip = ip
        self.sample_rate = SAMPLE_RATE
        self.center_frequency = SIGNAL_FREQUENCY
        self.gain = 20.0
        self.bandwidth = "2e6"
        self.connected = False
        
        self.usrp = None
        self.streamer = None
        self.stream_args = None
        self.stream_cmd = None
        
        # Buffer for recv
        self.recv_buffer = None
        self.metadata = None

    def connect(self) -> bool:
        if self.connected:
            return True
            
        import logging
        logger = logging.getLogger("USRPX310Source")
        
        import uhd
        logger.info(f"[USRP] Connecting to USRP at {self.ip}")
        logger.info(f"[USRP] Opening MultiUSRP at {self.ip}")
        self.usrp = uhd.usrp.MultiUSRP(f"addr={self.ip}")
        logger.info("[USRP] Loading FPGA")
        
        mboard = self.usrp.get_mboard_name()
        rx_channels = self.usrp.get_rx_num_channels()
        tx_channels = self.usrp.get_tx_num_channels()
        logger.info(f"[USRP] Connected | Motherboard: {mboard} | RX Channels: {rx_channels} | TX Channels: {tx_channels}")
        
        # Set parameters
        logger.info("[USRP] Configuring Receiver")
        self.usrp.set_rx_rate(self.sample_rate, 0)
        self.usrp.set_rx_freq(uhd.types.TuneRequest(self.center_frequency), 0)
        self.usrp.set_rx_gain(self.gain, 0)
        self.usrp.set_rx_antenna("RX2", 0)
        
        try:
            self.usrp.set_rx_bandwidth(float(self.bandwidth), 0)
        except ValueError:
            pass
            
        # Setup streaming
        logger.info("[USRP] Creating RX Streamer")
        self.stream_args = uhd.usrp.StreamArgs("fc32", "sc16")
        self.stream_args.channels = [0]
        self.streamer = self.usrp.get_rx_stream(self.stream_args)
        
        logger.info("[USRP] Starting Stream")
        self.stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
        self.stream_cmd.stream_now = True
        self.streamer.issue_stream_cmd(self.stream_cmd)
        
        self.metadata = uhd.types.RXMetadata()
        
        self.connected = True
        return True

    def set_frequency(self, frequency: float) -> None:
        self.center_frequency = float(frequency)
        if self.connected and self.usrp:
            import uhd
            self.usrp.set_rx_freq(uhd.types.TuneRequest(self.center_frequency), 0)

    def set_sample_rate(self, sample_rate: float) -> None:
        self.sample_rate = float(sample_rate)
        if self.connected and self.usrp:
            self.usrp.set_rx_rate(self.sample_rate, 0)

    def set_gain(self, gain: float) -> None:
        self.gain = float(gain)
        if self.connected and self.usrp:
            self.usrp.set_rx_gain(self.gain, 0)

    def set_bandwidth(self, bandwidth: str) -> None:
        self.bandwidth = str(bandwidth)
        if self.connected and self.usrp:
            try:
                self.usrp.set_rx_bandwidth(float(self.bandwidth), 0)
            except ValueError:
                pass

    def set_antenna(self, antenna: str) -> None:
        if self.connected and self.usrp:
            self.usrp.set_rx_antenna(antenna, 0)

    def set_rx_freq(self, frequency: float) -> None:
        self.set_frequency(frequency)

    def set_rx_gain(self, gain: float) -> None:
        self.set_gain(gain)

    def set_rx_rate(self, sample_rate: float) -> None:
        self.set_sample_rate(sample_rate)

    def set_rx_bandwidth(self, bandwidth: str) -> None:
        self.set_bandwidth(bandwidth)

    def read(self, num_samples: int) -> np.ndarray:
        if not self.connected or not self.streamer:
            # Fallback if connection dropped or testing
            time.sleep(num_samples / self.sample_rate)
            return np.zeros(num_samples, dtype=np.complex64)
            
        import uhd
        if self.recv_buffer is None or len(self.recv_buffer) != num_samples:
            self.recv_buffer = np.zeros(num_samples, dtype=np.complex64)
            
        try:
            num_rx = self.streamer.recv(self.recv_buffer, self.metadata)
            if num_rx < num_samples:
                # Pad with zeros if we didn't get enough
                self.recv_buffer[num_rx:] = 0
                
            # Log overflow
            if self.metadata.error_code == uhd.types.RXMetadataErrorCode.overflow:
                from backend.state import STATE
                STATE["rx_overflows"] = STATE.get("rx_overflows", 0) + 1
            elif not hasattr(self, "_logged_recv"):
                import logging
                logging.getLogger("USRPX310Source").info("[USRP] Receiving IQ")
                self._logged_recv = True
                
            return self.recv_buffer.copy()
        except Exception as e:
            self.connected = False
            raise e

    def stop(self):
        if self.connected and self.streamer:
            import uhd
            stop_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
            self.streamer.issue_stream_cmd(stop_cmd)
        self.connected = False
