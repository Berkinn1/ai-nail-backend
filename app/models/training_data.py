"""
Training data model for active learning
"""
from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class TrainingData(Base):
    """Training data queue for active learning"""

    __tablename__ = "training_data"

    id = Column(Integer, primary_key=True, index=True)
    photo_id = Column(Integer, ForeignKey("photos.id"), nullable=False, index=True)

    # Original AI prediction
    original_annotation = Column(JSON)

    # Admin-corrected annotation
    corrected_annotation = Column(JSON)

    # Roboflow upload status
    added_to_dataset = Column(Boolean, default=False, index=True)
    added_at = Column(DateTime)

    # Quality metrics
    correction_type = Column(String(50))  # 'minor', 'major', 'complete_redo'
    improvement_score = Column(Float)  # How much better the correction is

    # Notes
    improvement_notes = Column(Text)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_by = Column(Integer, ForeignKey("users.id"))  # Admin who corrected

    # Relationships
    photo = relationship("Photo")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        status = "✓ Added" if self.added_to_dataset else "⏳ Pending"
        return f"<TrainingData {self.id} - Photo {self.photo_id} - {status}>"
