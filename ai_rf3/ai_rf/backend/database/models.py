"""SQLAlchemy models for the RF platform database."""

from __future__ import annotations

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from backend.database.connection import Base


class IQRecording(Base):
    """Persisted IQ recording metadata."""

    __tablename__ = "iq_recordings"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    path = Column(String(1024), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FFTFrame(Base):
    """Persisted FFT frame metadata."""

    __tablename__ = "fft_frames"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(255), nullable=False)
    frame_id = Column(Integer, nullable=False)
    peak_frequency = Column(Float, nullable=False)
    peak_power = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Detection(Base):
    """Persisted detection metadata."""

    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    signal_type = Column(String(255), nullable=False)
    frequency = Column(Float, nullable=False)
    power = Column(Float, nullable=False)
    threat_score = Column(Float, nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Classification(Base):
    """Persisted classification output."""

    __tablename__ = "classifications"

    id = Column(Integer, primary_key=True, index=True)
    prediction = Column(String(255), nullable=False)
    confidence = Column(Float, nullable=False)
    threat_score = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Device(Base):
    """Persisted device metadata."""

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    source_type = Column(String(255), nullable=False)
    ip_address = Column(String(255), nullable=True)
    connected = Column(Boolean, default=True)


class SystemLog(Base):
    """Persisted system log entry."""

    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
