"""
Photo model
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Photo(Base):
    """Photo uploaded by user"""

    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    s3_key = Column(String(500), nullable=False)
    s3_url = Column(String(1000), nullable=False)
    original_filename = Column(String(255))
    status = Column(String(50), default="uploaded", index=True)
    # Status options: 'uploaded', 'analyzing', 'completed', 'failed', 'rejected'
    uploaded_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="photos")
    analyses = relationship("Analysis", back_populates="photo", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Photo {self.id} - {self.status}>"
