"""CRUD helpers for backend persistence."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from backend.database.models import Classification, Detection, Device, FFTFrame, IQRecording, SystemLog


def create_iq_recording(session: Session, name: str, path: str) -> IQRecording:
    record = IQRecording(name=name, path=path)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def create_fft_frame(session: Session, source: str, frame_id: int, peak_frequency: float, peak_power: float) -> FFTFrame:
    record = FFTFrame(source=source, frame_id=frame_id, peak_frequency=peak_frequency, peak_power=peak_power)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def create_detection(session: Session, signal_type: str, frequency: float, power: float, threat_score: float) -> Detection:
    record = Detection(signal_type=signal_type, frequency=frequency, power=power, threat_score=threat_score)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def create_classification(session: Session, prediction: str, confidence: float, threat_score: float) -> Classification:
    record = Classification(prediction=prediction, confidence=confidence, threat_score=threat_score)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def create_device(session: Session, name: str, source_type: str, ip_address: str | None = None) -> Device:
    record = Device(name=name, source_type=source_type, ip_address=ip_address)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def create_system_log(session: Session, message: str) -> SystemLog:
    record = SystemLog(message=message)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record
