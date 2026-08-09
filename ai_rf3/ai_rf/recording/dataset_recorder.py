"""Dataset recorder for capturing labeled RF data."""

import json
import logging
import os
import threading
from datetime import datetime
import numpy as np

from backend.state import STATE


class DatasetRecorder:
    def __init__(self, base_dir="dataset"):
        self.base_dir = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), base_dir)
        self.logger = logging.getLogger("DatasetRecorder")
        self.lock = threading.Lock()
        
    def record_capture(self, label: str):
        """Records a single capture of current data."""
        with self.lock:
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                label_dir = os.path.join(self.base_dir, label)
                os.makedirs(label_dir, exist_ok=True)
                
                # Fetch data from STATE
                iq = STATE.get("last_iq", None)
                if iq is None:
                    self.logger.warning("No IQ data available to record.")
                    return False
                    
                metadata = {
                    "Frequency": STATE.get("frequency", 0),
                    "Sample_Rate": STATE.get("sample_rate", 0),
                    "Gain": STATE.get("gain", 0),
                    "Bandwidth": STATE.get("bandwidth", "2e6"),
                    "FFT_Size": STATE.get("fft_size", 1024),
                    "Window": STATE.get("window", "hann"),
                    "USRP_Serial": STATE.get("usrp_serial", "Unknown"),
                    "Timestamp": timestamp,
                    "Signal_Label": label
                }
                
                # Save IQ
                iq_path = os.path.join(label_dir, f"{timestamp}_iq.npy")
                np.save(iq_path, np.asarray(iq))
                
                # Save FFT
                packet = STATE.get("last_packet", None)
                if packet and "spectrum" in packet:
                    fft_data = packet["spectrum"]
                    fft_path = os.path.join(label_dir, f"{timestamp}_fft.npy")
                    np.save(fft_path, np.asarray(fft_data))
                
                # Save Metadata
                meta_path = os.path.join(label_dir, f"{timestamp}_meta.json")
                with open(meta_path, "w") as f:
                    json.dump(metadata, f, indent=4)
                    
                import matplotlib.pyplot as plt
                
                waterfall_history = STATE.get("last_waterfall_history", None)
                if waterfall_history is not None:
                    plt.figure(figsize=(10, 6))
                    plt.imshow(waterfall_history, aspect='auto', cmap='viridis')
                    plt.axis('off')
                    wf_path = os.path.join(label_dir, f"{timestamp}_waterfall.png")
                    plt.savefig(wf_path, bbox_inches='tight', pad_inches=0)
                    plt.close()
                    
                spectrogram_history = STATE.get("last_spectrogram_history", None)
                if spectrogram_history is not None:
                    plt.figure(figsize=(10, 6))
                    plt.imshow(spectrogram_history, aspect='auto', cmap='plasma')
                    plt.axis('off')
                    sg_path = os.path.join(label_dir, f"{timestamp}_spectrogram.png")
                    plt.savefig(sg_path, bbox_inches='tight', pad_inches=0)
                    plt.close()
                
                self.logger.info(f"Recorded dataset for {label} at {timestamp}")
                return True
            except Exception as e:
                self.logger.error(f"Failed to record dataset: {e}")
                return False

dataset_recorder = DatasetRecorder()
