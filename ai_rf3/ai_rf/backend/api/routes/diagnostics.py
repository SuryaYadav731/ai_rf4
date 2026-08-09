"""System Environment Diagnostics API."""

import os
import sys
import platform
import subprocess
import traceback
from fastapi import APIRouter
from backend.state import STATE
import psutil

router = APIRouter(prefix="/api/system", tags=["diagnostics"])

@router.get("/environment")
def get_environment() -> dict[str, object]:
    """Returns details about the backend Python environment."""
    
    uhd_import = False
    uhd_version = "Unknown"
    import_error = None
    
    try:
        import uhd
        uhd_import = True
        uhd_version = getattr(uhd, "__version__", "Unknown")
    except Exception as e:
        import_error = traceback.format_exc()
        
    python_exe = sys.executable
    is_radioconda = "radioconda" in python_exe.lower()
    
    return {
        "python": python_exe,
        "python_version": sys.version,
        "uhd_import": uhd_import,
        "uhd_version": uhd_version,
        "import_error": import_error,
        "platform": platform.platform(),
        "path": os.environ.get("PATH", ""),
        "pythonpath": os.environ.get("PYTHONPATH", ""),
        "virtual_env": os.environ.get("VIRTUAL_ENV", ""),
        "radioconda": is_radioconda
    }

@router.get("/diagnostics")
def run_diagnostics() -> dict[str, object]:
    """Executes uhd_usrp_probe and uhd_find_devices to verify hardware bypasses python bindings."""
    
    probe_output = ""
    probe_success = False
    device_detected = False
    
    try:
        # Run uhd_find_devices
        find_res = subprocess.run(
            ["uhd_find_devices"], 
            capture_output=True, text=True, timeout=10
        )
        
        # Run uhd_usrp_probe against default IP
        probe_res = subprocess.run(
            ["uhd_usrp_probe", "--args", "addr=192.168.40.2"], 
            capture_output=True, text=True, timeout=15
        )
        
        probe_output = f"--- uhd_find_devices ---\nSTDOUT:\n{find_res.stdout}\nSTDERR:\n{find_res.stderr}\n\n"
        probe_output += f"--- uhd_usrp_probe ---\nSTDOUT:\n{probe_res.stdout}\nSTDERR:\n{probe_res.stderr}\n"
        
        probe_success = True
        device_detected = "X310" in probe_res.stdout or "UBX" in probe_res.stdout
        
    except Exception as e:
        probe_output = f"Subprocess execution failed: {traceback.format_exc()}"
        
    return {
        "probe_success": probe_success,
        "probe_output": probe_output,
        "device_detected": device_detected
    }

@router.get("/telemetry")
def get_telemetry() -> dict[str, object]:
    """Returns live telemetry of the SDR pipeline."""
    from backend.sdr.sdr_manager import sdr_manager
    from core.shared_queues import IQ_QUEUE, FFT_QUEUE
    
    cpu_usage = psutil.cpu_percent()
    memory_info = psutil.virtual_memory()
    
    return {
        "backend_connected": True,
        "sdr_state": sdr_manager.state,
        "usrp_connected": sdr_manager.driver.connected,
        "rx_stream_active": sdr_manager.stream_manager.thread is not None and sdr_manager.stream_manager.thread.is_alive(),
        "iq_samples_sec": STATE.get("receiver_fps", 0) * int(STATE.get("sample_rate", 2e6) * 0.05),
        "frequency": STATE.get("frequency", 0),
        "gain": STATE.get("gain", 0),
        "sample_rate": STATE.get("sample_rate", 0),
        "rx_overflows": STATE.get("rx_overflows", 0),
        "iq_queue_size": IQ_QUEUE.qsize(),
        "fft_queue_size": FFT_QUEUE.qsize(),
        "cpu_usage": cpu_usage,
        "memory_usage": memory_info.percent,
        "frames_processed": STATE.get("iq_frames_processed", 0)
    }

@router.get("/debug")
def get_debug() -> dict[str, object]:
    """Extensive debug context dump."""
    from backend.sdr.sdr_manager import sdr_manager
    from backend.api.routes import __name__ as routes_pkg
    
    uhd_status = "Not Imported"
    try:
        import uhd
        uhd_status = getattr(uhd, "__version__", "Imported")
    except Exception as e:
        uhd_status = f"Failed: {str(e)}"
        
    return {
        "python_executable": sys.executable,
        "conda_environment": os.environ.get("CONDA_DEFAULT_ENV", "Unknown"),
        "uhd_import_status": uhd_status,
        "backend_version": "1.0",
        "registered_routes": ["/api/sdr/connect", "/api/sdr/start", "/api/system/debug", "etc..."],
        "current_sdr_state": sdr_manager.state,
        "current_usrp_status": sdr_manager.driver.connected,
        "current_websocket_clients": 0 # This would need the actual connection manager to query accurately
    }
