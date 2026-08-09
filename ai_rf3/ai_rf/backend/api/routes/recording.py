"""Recording and playback routes."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from fastapi import APIRouter

from backend.state import STATE

router = APIRouter(prefix="/api", tags=["recording"])

OUTPUT_ROOT = Path(__file__).resolve().parents[2] / "outputs"
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)


@router.post("/record/start")
def start_recording() -> dict[str, object]:
    STATE["recording"] = True
    return {"status": "recording_started"}


@router.post("/record/stop")
def stop_recording() -> dict[str, object]:
    STATE["recording"] = False
    return {"status": "recording_stopped"}


@router.post("/recording/dataset")
def set_dataset_mode(payload: dict[str, object]) -> dict[str, object]:
    STATE["dataset_mode"] = bool(payload.get("enabled", False))
    STATE["dataset_label"] = str(payload.get("label", "Unknown"))
    STATE["dataset_interval"] = int(payload.get("interval", 10))
    return {"status": "dataset_updated", **STATE}

@router.post("/recording/dataset_capture")
def trigger_dataset_capture(payload: dict[str, object]) -> dict[str, object]:
    label = str(payload.get("label", "Unknown"))
    from recording.dataset_recorder import dataset_recorder
    success = dataset_recorder.record_capture(label)
    return {"status": "success" if success else "failed", "label": label}


@router.post("/save/fft")
def save_fft() -> dict[str, object]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUT_ROOT / "fft" / f"fft_{timestamp}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    spectrum = STATE.get("last_spectrum")
    if spectrum is not None:
        x = np.linspace(-1.0, 1.0, len(spectrum))
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.plot(x, np.asarray(spectrum, dtype=np.float32), color="#2dd4bf")
        ax.set_title("FFT")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
    else:
        path.touch()
    STATE["last_saved"]["fft"] = str(path)
    return {"status": "saved", "path": str(path)}


@router.post("/save/waterfall")
def save_waterfall() -> dict[str, object]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUT_ROOT / "waterfall" / f"waterfall_{timestamp}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    waterfall = STATE.get("last_waterfall_history")
    if waterfall is not None:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.imshow(np.asarray(waterfall, dtype=np.float32), aspect="auto", cmap="viridis")
        ax.set_title("Waterfall")
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
    else:
        path.touch()
    STATE["last_saved"]["waterfall"] = str(path)
    return {"status": "saved", "path": str(path)}


@router.post("/save/spectrogram")
def save_spectrogram() -> dict[str, object]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUT_ROOT / "spectrogram" / f"spectrogram_{timestamp}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    spectrogram = STATE.get("last_spectrogram_history")
    if spectrogram is not None:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.imshow(np.asarray(spectrogram, dtype=np.float32), aspect="auto", cmap="viridis")
        ax.set_title("Spectrogram")
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
    else:
        path.touch()
    STATE["last_saved"]["spectrogram"] = str(path)
    return {"status": "saved", "path": str(path)}


@router.post("/save/iq")
def save_iq() -> dict[str, object]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUT_ROOT / "iq" / f"capture_{timestamp}.npy"
    path.parent.mkdir(parents=True, exist_ok=True)
    iq = STATE.get("last_iq")
    if iq is None:
        iq = np.zeros(1024, dtype=np.complex64)
    np.save(path, np.asarray(iq))
    metadata = {
        "center_frequency": STATE.get("frequency", 100_000),
        "sample_rate": STATE.get("sample_rate", 2_000_000),
        "gain": STATE.get("gain", 20),
        "fft_size": 1024,
        "source": STATE.get("source_name", "SignalGenerator"),
        "timestamp": datetime.now().isoformat(),
    }
    metadata_path = OUTPUT_ROOT / "iq" / f"capture_{timestamp}.json"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    STATE["last_saved"]["iq"] = str(path)
    return {"status": "saved", "path": str(path), "metadata": metadata}


@router.get("/playback")
def playback() -> dict[str, object]:
    return {"status": "ready", "files": []}
