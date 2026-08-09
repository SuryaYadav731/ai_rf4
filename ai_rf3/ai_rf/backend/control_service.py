"""Runtime control service for live SDR configuration updates."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from backend.state import STATE
from backend.config import SETTINGS
from acquisition.source_manager import SourceManager
from backend.live_pipeline_manager import live_pipeline_manager


class ControlService:
    """Apply frontend control changes to the active receiver and FFT pipeline."""

    def __init__(self) -> None:
        self.logger = logging.getLogger("ControlService")
        self.source_manager = SourceManager(mode=STATE.get("mode", "demo"))

    def _get_receiver(self):
        return STATE.get("receiver")

    def _get_source(self):
        receiver = self._get_receiver()
        return getattr(receiver, "source", None) if receiver is not None else None

    def _normalize_profile(self, profile: Any) -> str:
        value = str(profile or "").strip().lower().replace(" ", "_").replace("-", "_")
        mapping = {
            "single_tone": "single_tone",
            "single": "single_tone",
            "multiple_tone": "multi_tone",
            "multi_tone": "multi_tone",
            "fm_broadcast": "fm",
            "fm": "fm",
            "am": "am",
            "bluetooth_like": "bluetooth_like",
            "bluetooth": "bluetooth_like",
            "wifi_like": "wifi_like",
            "wifi": "wifi_like",
            "drone_control_link": "drone_like",
            "drone": "drone_like",
            "lora": "lora",
            "ads_b": "adsb",
            "adsb": "adsb",
            "ais": "ais",
            "noise_only": "noise",
            "noise": "noise",
            "unknown_signal": "unknown",
            "unknown": "unknown",
        }
        return mapping.get(value, value or "single_tone")

    def _apply_source_settings(self) -> None:
        source = self._get_source()
        if source is None:
            return

        frequency = float(STATE.get("frequency", 433.92e6))
        sample_rate = float(STATE.get("sample_rate", 2e6))
        gain = float(STATE.get("gain", 20))
        bandwidth = STATE.get("bandwidth", "auto")
        profile = self._normalize_profile(STATE.get("source_profile", "single_tone"))
        STATE["source_profile"] = profile

        if hasattr(source, "set_frequency"):
            source.set_frequency(frequency)
        else:
            setattr(source, "frequency", frequency)

        if hasattr(source, "set_sample_rate"):
            source.set_sample_rate(sample_rate)
        else:
            setattr(source, "sample_rate", sample_rate)

        if hasattr(source, "set_gain"):
            source.set_gain(gain)
        elif hasattr(source, "set_rx_gain"):
            source.set_rx_gain(gain)
        else:
            setattr(source, "gain", gain)

        if hasattr(source, "set_bandwidth"):
            source.set_bandwidth(bandwidth)
        elif hasattr(source, "set_rx_bandwidth"):
            source.set_rx_bandwidth(bandwidth)
        else:
            setattr(source, "bandwidth", bandwidth)

        if hasattr(source, "set_profile"):
            source.set_profile(profile)
        elif hasattr(source, "set_mode"):
            source.set_mode(profile)

        self.source_manager.configure(
            frequency=frequency,
            sample_rate=sample_rate,
            gain=gain,
            bandwidth=bandwidth,
            profile=profile,
        )

    def _apply_fft_settings(self) -> None:
        fft_thread = STATE.get("fft_thread")
        if fft_thread is None:
            return
        fft_thread.fft_size = int(STATE.get("fft_size", 1024))
        fft_thread.sample_rate = float(STATE.get("sample_rate", 2e6))
        fft_thread.center_frequency = float(STATE.get("frequency", 433.92e6))
        fft_thread.window_type = str(STATE.get("window_type", "hann"))
        fft_thread.window = fft_thread._build_window()
        fft_thread.max_hold = fft_thread.max_hold.astype(np.float32) if hasattr(fft_thread, "max_hold") else fft_thread.max_hold

    def detect_usrp(self) -> dict[str, Any]:
        info: dict[str, Any] = {
            "device": "NI USRP X310",
            "ip": SETTINGS.usrp_ip,
            "connected": False,
            "uhd_available": False,
            "fpga_version": None,
            "uhd_version": None,
            "motherboard": None,
            "rx_channels": None,
            "clock_source": None,
            "gpsdo": None,
            "reference_lock": None,
            "lo_lock": None,
        }
        try:
            import uhd  # type: ignore
        except Exception:
            return info

        info["uhd_available"] = True
        
        # Do NOT use uhd.usrp.find() here. 
        # Only use the active MultiUSRP instance from live_pipeline_manager if it exists.
        from backend.live_pipeline_manager import live_pipeline_manager
        if live_pipeline_manager.state in ("CONNECTED", "STREAMING") and live_pipeline_manager.receiver and hasattr(live_pipeline_manager.receiver, "source"):
            usrp_src = live_pipeline_manager.receiver.source
            if getattr(usrp_src, "connected", False) and getattr(usrp_src, "usrp", None):
                info["connected"] = True
                try:
                    info["motherboard"] = usrp_src.usrp.get_mboard_name()
                    info["rx_channels"] = usrp_src.usrp.get_rx_num_channels()
                except Exception:
                    pass
        
        return info

    def get_device_status(self) -> dict[str, Any]:
        receiver = self._get_receiver()
        source = self._get_source()

        # Determine connected status: check sdr_manager for live mode, or demo fallback
        from backend.sdr.sdr_manager import sdr_manager
        sdr_hw_connected = sdr_manager.driver.connected
        demo_connected = STATE.get("mode", "demo") == "demo"
        is_connected = sdr_hw_connected or demo_connected or bool(STATE.get("sdr_connected", False))

        status = {
            "running": bool(STATE.get("running", False)),
            "paused": bool(STATE.get("paused", False)),
            "mode": STATE.get("mode", "demo"),
            "source": STATE.get("source_name", SETTINGS.source_name),
            "source_type": STATE.get("source_type", SETTINGS.source_type),
            "frequency": float(STATE.get("frequency", 433.92e6)),
            "sample_rate": float(STATE.get("sample_rate", 2e6)),
            "fft_size": int(STATE.get("fft_size", 1024)),
            "gain": float(STATE.get("gain", 20)),
            "window": STATE.get("window_type", "hann"),
            "bandwidth": STATE.get("bandwidth", "auto"),
            "antenna": STATE.get("antenna", "Auto"),
            "dropped_frames": int(STATE.get("dropped_frames", 0)),
            "frame_count": int(STATE.get("frame_count", 0)),
            "receiver_fps": STATE.get("receiver_fps"),
            "fft_fps": STATE.get("fft_fps"),
            "processing_time_ms": STATE.get("processing_time_ms"),
            "source_profile": STATE.get("source_profile", "single_tone"),
            "connected": is_connected,
            "sdr_connected": sdr_hw_connected,
            "connection_state": STATE.get("connection_state", "DEMO_IDLE"),
            "sdr_state": sdr_manager.state,
        }
        status.update(self.detect_usrp())
        return status

    def get_device_info(self) -> dict[str, Any]:
        status = self.get_device_status()
        status["usrp_ip"] = SETTINGS.usrp_ip
        status["fft_size"] = int(STATE.get("fft_size", 1024))
        status["sample_rate"] = float(STATE.get("sample_rate", 2e6))
        return status

    def set_source(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = payload or {}
        value = str(payload.get("source") or payload.get("mode") or "demo").lower()
        profile = self._normalize_profile(payload.get("profile") or payload.get("source_profile") or payload.get("mode") or "single_tone")

        if profile in {
            "single_tone",
            "multiple_tone",
            "multi_tone",
            "noise",
            "fm",
            "am",
            "bluetooth",
            "wifi",
            "drone",
            "lora",
            "adsb",
            "ais",
            "unknown",
        }:
            STATE["source_profile"] = profile
            self._apply_source_settings()
            return {"status": "profile_updated", "profile": profile}

        if value in {"demo", "signal_generator", "signal", "sim"}:
            STATE["mode"] = "demo"
            STATE["connection_state"] = "DEMO_IDLE"
            STATE["source_type"] = "signal_generator"
            STATE["source_name"] = "SignalGenerator"
            self.source_manager.set_mode("demo")
            receiver = self._get_receiver()
            if receiver is not None and hasattr(receiver, "set_source"):
                receiver.set_source(source_type="signal_generator", source_name="SignalGenerator")
            self._apply_source_settings()
            return {"status": "demo_mode", "source": STATE["source_name"]}

        if value in {"live", "usrp", "usrp_x310"}:
            from backend.pipeline_controller import pipeline_controller
            pipeline_controller._teardown_demo()
            addr = payload.get("addr", "192.168.40.2")
            result = live_pipeline_manager.connect_usrp(addr=addr)
            
            # Re-apply static settings to newly instantiated source if possible
            if result.get("success"):
                self._apply_source_settings()
                
            # The frontend wants success, connected, streaming to know whether it can switch
            return {
                "status": "live_mode", 
                "source": STATE["source_name"], 
                "success": result.get("success", False),
                "connected": result.get("connected", False),
                "streaming": result.get("streaming", False),
                "error": result.get("error", None)
            }

        return {"status": "unknown_source", "source": value}

    def set_antenna(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = str(payload.get("antenna", payload.get("value", STATE.get("antenna", "Auto"))))
        STATE["antenna"] = value
        return {"status": "antenna_updated", "antenna": value}

    def clear(self) -> dict[str, Any]:
        for key in ("last_spectrum", "last_waterfall", "last_spectrogram", "last_waterfall_history", "last_spectrogram_history"):
            STATE[key] = None
            
        # Hard wipe the actual FFT buffers if running
        fft_thread = STATE.get("fft_thread")
        if fft_thread is not None:
            fft_thread.max_hold = np.full(fft_thread.fft_size, -200.0, dtype=np.float32)
            fft_thread.waterfall_history.fill(0)
            fft_thread.spectrogram_history.fill(0)
            
        return {"status": "cleared"}

    def reset(self) -> dict[str, Any]:
        STATE.update({
            "running": False,
            "paused": False,
            "frequency": 433_920_000,
            "sample_rate": 2_000_000,
            "gain": 20,
            "bandwidth": "auto",
            "window_type": "hann",
            "fft_size": 1024,
            "source_profile": "single_tone",
            "antenna": "Auto",
            "dropped_frames": 0,
            "frame_count": 0,
        })
        self.clear() # Wipe buffers during reset
        self._apply_source_settings()
        self._apply_fft_settings()
        return {"status": "reset"}

    def set_frequency(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = float(payload.get("frequency", payload.get("value", STATE.get("frequency", 433.92e6))))
        STATE["frequency"] = value
        self._apply_source_settings()
        self._apply_fft_settings()
        return {"status": "frequency_updated", "frequency": value}

    def set_sample_rate(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = float(payload.get("sample_rate", payload.get("value", STATE.get("sample_rate", 2e6))))
        STATE["sample_rate"] = value
        self._apply_source_settings()
        self._apply_fft_settings()
        return {"status": "sample_rate_updated", "sample_rate": value}

    def set_gain(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = float(payload.get("gain", payload.get("value", STATE.get("gain", 20))))
        STATE["gain"] = value
        self._apply_source_settings()
        return {"status": "gain_updated", "gain": value}

    def set_window(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = str(payload.get("window", payload.get("value", STATE.get("window_type", "hann"))))
        STATE["window_type"] = value
        self._apply_fft_settings()
        return {"status": "window_updated", "window": value}

    def set_fft_size(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = int(payload.get("fft_size", payload.get("value", STATE.get("fft_size", 1024))))
        STATE["fft_size"] = value
        self._apply_fft_settings()
        return {"status": "fft_size_updated", "fft_size": value}

    def set_bandwidth(self, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        value = str(payload.get("bandwidth", payload.get("value", STATE.get("bandwidth", "auto"))))
        STATE["bandwidth"] = value
        self._apply_source_settings()
        return {"status": "bandwidth_updated", "bandwidth": value}

    def start(self) -> dict[str, Any]:
        if STATE.get("mode") == "demo":
            STATE["connection_state"] = "DEMO_RUNNING"
        else:
            if STATE.get("connection_state") == "LIVE_CONNECTED":
                STATE["connection_state"] = "LIVE_STREAMING"
            
        STATE["running"] = True
        STATE["paused"] = False
        self._apply_source_settings()
        self._apply_fft_settings()
        return {"status": "started", "running": True}

    def stop(self) -> dict[str, Any]:
        STATE["running"] = False
        STATE["paused"] = False
        if STATE.get("mode") == "live":
            STATE["connection_state"] = "STOPPED"
        else:
            STATE["connection_state"] = "DEMO_IDLE"
        return {"status": "stopped", "running": False}

    def pause(self) -> dict[str, Any]:
        STATE["paused"] = True
        return {"status": "paused", "paused": True}

    def resume(self) -> dict[str, Any]:
        STATE["paused"] = False
        STATE["running"] = True
        return {"status": "resumed", "paused": False, "running": True}


control_service = ControlService()
