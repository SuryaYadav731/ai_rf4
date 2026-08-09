"""Dedicated UHD driver wrapper for direct MultiUSRP connection."""

import logging
from typing import Any, Dict

class UHDDriver:
    """Manages direct hardware connection using uhd.usrp.MultiUSRP."""

    def __init__(self):
        self.logger = logging.getLogger("UHDDriver")
        self.usrp = None
        self.ip_addr = None
        self.connected = False

    def test_connection(self, addr: str) -> Dict[str, Any]:
        """Test connection strictly without creating a stream."""
        self.logger.info(f"Testing MultiUSRP connection to {addr}...")
        try:
            import uhd # type: ignore
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            self.logger.error(f"UHD Import Failed:\n{tb}")
            return {"success": False, "error": f"ImportError: {str(e)}\n\nTraceback:\n{tb}"}

        try:
            self.logger.info("Creating MultiUSRP...")
            usrp = uhd.usrp.MultiUSRP(f"addr={addr}")
            
            self.logger.info("Connected.")
            
            mboard = usrp.get_mboard_name()
            self.logger.info(f"Reading motherboard: {mboard}")
            
            rx_boards = usrp.get_rx_subdev_name()
            tx_boards = usrp.get_tx_subdev_name()
            self.logger.info(f"Reading daughterboards: RX={rx_boards} TX={tx_boards}")
            
            fpga_version = "Unknown"
            try:
                tree = usrp.get_tree()
                if tree.exists("/mboards/0/fpga_version"):
                    fpga_version = tree.access_str("/mboards/0/fpga_version").get()
                self.logger.info(f"Reading FPGA version: {fpga_version}")
            except Exception as e:
                self.logger.warning(f"Could not read FPGA version: {e}")

            metadata = {
                "success": True,
                "motherboard": mboard,
                "rx_channels": usrp.get_rx_num_channels(),
                "tx_channels": usrp.get_tx_num_channels(),
                "gpsdo": "Present" if "gpsdo" in str(usrp.get_mboard_sensor_names(0)).lower() else "Not Detected",
                "firmware": "Unknown",
                "fpga_version": fpga_version
            }
            try:
                rx_info = usrp.get_usrp_rx_info()
                metadata["serial"] = rx_info.get("mboard_serial", "Unknown")
            except Exception as e:
                self.logger.warning(f"Could not read serial info: {e}")
            return metadata
        except Exception as e:
            import traceback
            self.logger.error(f"Failed to connect to USRP at {addr}: {e}\n{traceback.format_exc()}")
            return {"success": False, "error": f"UHD Exception: {str(e)}"}

    def connect(self, addr: str) -> Dict[str, Any]:
        """Establish direct connection for streaming."""
        self.logger.info(f"Opening MultiUSRP at {addr}...")
        try:
            import uhd
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            self.logger.error(f"UHD Import Failed:\n{tb}")
            return {"success": False, "error": f"ImportError: {str(e)}\n\nTraceback:\n{tb}"}

        try:
            self.logger.info("Creating MultiUSRP...")
            self.usrp = uhd.usrp.MultiUSRP(f"addr={addr}")
            self.ip_addr = addr
            self.connected = True
            
            self.logger.info("Connected.")
            self.logger.info(f"UHD Version: {uhd.__version__}")
            
            mboard = self.usrp.get_mboard_name()
            self.logger.info(f"[STAGE 1 TRACE] Motherboard: {mboard}")
            
            # Print comprehensive diagnostics
            self.logger.info("[STAGE 1] USRP Connected")
            try:
                rx_info = self.usrp.get_usrp_rx_info()
                self.logger.info(f"[STAGE 1] Serial: {rx_info.get('mboard_serial', 'Unknown')}")
            except Exception as e:
                import traceback
                self.logger.error(f"Failed to read serial: {e}\n{traceback.format_exc()}")
            
            try:
                tree = self.usrp.get_tree()
                if tree.exists("/mboards/0/fpga_version"):
                    self.logger.info(f"[STAGE 1] FPGA: {tree.access_str('/mboards/0/fpga_version').get()}")
            except Exception as e:
                import traceback
                self.logger.error(f"Failed to read FPGA: {e}\n{traceback.format_exc()}")

            self.logger.info(f"[STAGE 1] RX Channels: {self.usrp.get_rx_num_channels()}")
            self.logger.info(f"[STAGE 1] TX Channels: {self.usrp.get_tx_num_channels()}")
            self.logger.info(f"[STAGE 1 TRACE] Clock Source: {self.usrp.get_clock_source(0)}")
            self.logger.info(f"[STAGE 1 TRACE] GPSDO: {'Present' if 'gpsdo' in str(self.usrp.get_mboard_sensor_names(0)).lower() else 'Not Detected'}")
            
            return {"success": True}
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            self.usrp = None
            self.connected = False
            self.logger.error(f"UHD Connection Failed:\n{tb}")
            return {"success": False, "error": f"RuntimeError: {str(e)}\n\nTraceback:\n{tb}"}

    def configure(self, freq: float, rate: float, gain: float, bandwidth: str, antenna: str) -> bool:
        if not self.connected or not self.usrp:
            return False
            
        self.logger.info(f"Configuring Receiver: Freq={freq}Hz, Rate={rate}Hz, Gain={gain}dB")
        import uhd
        try:
            # Stage 1: Validate Parameters (basic checks)
            if freq <= 0 or rate <= 0 or gain < 0:
                self.logger.error(f"[STAGE 1] Invalid parameters: freq={freq}, rate={rate}, gain={gain}")
                return False
                
            self.logger.info(f"[STAGE 1] Parameters Validated: freq={freq}, rate={rate}, gain={gain}, bw={bandwidth}, ant={antenna}")

            self.usrp.set_rx_freq(uhd.libpyuhd.types.tune_request(freq), 0)
            self.usrp.set_rx_rate(rate, 0)
            self.usrp.set_rx_gain(gain, 0)
            if bandwidth != "auto":
                self.usrp.set_rx_bandwidth(float(bandwidth), 0)
            if antenna != "Auto":
                try:
                    self.usrp.set_rx_antenna(antenna, 0)
                except Exception as e:
                    import traceback
                    self.logger.error(f"Failed to set antenna: {e}\n{traceback.format_exc()}")
                    
            # Confirm active parameters
            self.logger.info(f"[STAGE 2] Configuration Complete")
            self.logger.info(f"[STAGE 2] Frequency: {self.usrp.get_rx_freq(0)} Hz")
            self.logger.info(f"[STAGE 2] Sample Rate: {self.usrp.get_rx_rate(0)} Hz")
            self.logger.info(f"[STAGE 2] Gain: {self.usrp.get_rx_gain(0)} dB")
            self.logger.info(f"[STAGE 2] Bandwidth: {self.usrp.get_rx_bandwidth(0)} Hz")
            self.logger.info(f"[STAGE 2] Channel: 0")
            self.logger.info(f"[STAGE 2] Antenna: {self.usrp.get_rx_antenna(0)}")
            self.logger.info(f"[STAGE 2] Clock Source: {self.usrp.get_clock_source(0)}")
            
            return True
        except Exception as e:
            import traceback
            self.logger.error(f"Configuration failed: {e}\n{traceback.format_exc()}")
            return False

    def disconnect(self):
        self.logger.info("Disconnecting USRP...")
        self.usrp = None
        self.connected = False
