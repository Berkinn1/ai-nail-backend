"""
Analysis model
"""
from sqlalchemy import Column, Integer, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Analysis(Base):
    """AI analysis of a photo"""

    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    photo_id = Column(Integer, ForeignKey("photos.id"), nullable=False, index=True)

    # Roboflow prediction data
    roboflow_prediction = Column(JSON)  # Raw prediction JSON

    # Coin detection
    coin_detected = Column(Boolean, default=False)
    coin_diameter_px = Column(Float)
    coin_center_x = Column(Integer)
    coin_center_y = Column(Integer)
    coin_radius = Column(Integer)

    # Measurement conversion
    pixel_to_mm_ratio = Column(Float)  # mm per pixel

    # Metadata
    confidence_score = Column(Float)  # Average confidence
    nails_detected_count = Column(Integer, default=0)

    # Who analyzed
    analyzed_by = Column(Integer, ForeignKey("users.id"))  # Admin who triggered
    analyzed_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Admin review
    admin_approved = Column(Boolean, default=False)
    admin_notes = Column(JSON)  # Admin comments/corrections
    reviewed_at = Column(DateTime)

    # Relationships
    photo = relationship("Photo", back_populates="analyses")
    nail_measurements = relationship(
        "NailMeasurement",
        back_populates="analysis",
        cascade="all, delete-orphan"
    )
    analyzer = relationship("User", foreign_keys=[analyzed_by])

    def __repr__(self):
        return f"<Analysis {self.id} - Photo {self.photo_id} - {self.nails_detected_count} nails>"
