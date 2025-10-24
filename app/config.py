"""
Application configuration
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    # App
    APP_NAME: str = "AI Nail Measurement API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Database
    DATABASE_URL: str

    # Roboflow
    ROBOFLOW_API_KEY: str
    ROBOFLOW_WORKSPACE: str = "your_workspace_name"
    ROBOFLOW_PROJECT: str = "nail-segmentation-v1"
    ROBOFLOW_VERSION: int = 1

    # AWS
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "nail-photos-prod"

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Coin Detection
    COIN_DIAMETER_MM: float = 24.5
    COIN_MIN_RADIUS_PX: int = 50
    COIN_MAX_RADIUS_PX: int = 200

    # AI Model
    DEFAULT_CONFIDENCE: int = 40
    DEFAULT_OVERLAP: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert ALLOWED_ORIGINS string to list"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


# Global settings instance
settings = Settings()
