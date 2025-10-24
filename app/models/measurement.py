"""
Nail measurement model
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class NailMeasurement(Base):
    """Individual nail measurement from analysis"""

    __tablename__ = "nail_measurements"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False, index=True)

    # Finger identification
    finger_name = Column(String(50))  # thumb, index, middle, ring, pinky, unknown
    hand = Column(String(10))  # left, right, unknown

    # Polygon data
    polygon_points = Column(JSON)  # [[x1, y1], [x2, y2], ...]

    # Measurements in mm
    width_mm = Column(Float)
    height_mm = Column(Float)
    area_mm2 = Column(Float)

    # Measurements in pixels
    width_px = Column(Float)
    height_px = Column(Float)
    area_px = Column(Float)

    # Additional metrics
    aspect_ratio = Column(Float)  # width / height
    perimeter_estimate_mm = Column(Float)

    # AI confidence
    confidence = Column(Float)  # 0.0 to 1.0

    # Manual corrections
    manually_corrected = Column(Boolean, default=False)
    corrected_by = Column(Integer, ForeignKey("users.id"))
    corrected_at = Column(DateTime)
    correction_notes = Column(JSON)

    # Relationships
    analysis = relationship("Analysis", back_populates="nail_measurements")
    corrector = relationship("User", foreign_keys=[corrected_by])

    def __repr__(self):
        return f"<NailMeasurement {self.id} - {self.finger_name} - {self.width_mm}x{self.height_mm}mm>"
