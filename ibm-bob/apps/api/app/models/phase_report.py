"""
SQLAlchemy ORM model for Phase Reports.
"""

from __future__ import annotations

import datetime

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String

from app.config.database import Base


class PhaseReportRecord(Base):
    """Stores generated phase completion reports with versioning and SHA256 checksums."""

    __tablename__ = "phase_report_records"

    report_id = Column(String(100), primary_key=True)
    project_id = Column(String(100), nullable=False, index=True)
    phase_id = Column(String(50), nullable=False, index=True)
    phase_number = Column(Integer, nullable=False, index=True)
    scan_id = Column(String(100), nullable=True, index=True)
    version = Column(String(20), nullable=False, default="1.0")
    status = Column(String(50), nullable=False, default="COMPLETED")
    completion_score = Column(Float, nullable=False, default=100.0)
    generated_at = Column(DateTime, nullable=False, default=datetime.datetime.utcnow)
    source_revision = Column(String(100), nullable=False, default="main")
    checksum_sha256 = Column(String(64), nullable=False)
    report_data = Column(JSON, nullable=False)
