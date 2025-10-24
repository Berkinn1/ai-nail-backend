"""
AWS S3 storage service
"""
import boto3
import os
from datetime import datetime
import uuid
from typing import Tuple, BinaryIO
from app.config import settings


class S3Service:
    """
    Service for AWS S3 file operations
    """

    def __init__(self):
        """Initialize S3 client"""
        try:
            self.s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
            self.bucket = settings.S3_BUCKET_NAME

            print(f"✅ S3 connected: {self.bucket}")

        except Exception as e:
            print(f"❌ S3 initialization failed: {e}")
            print("⚠️  Please check your AWS credentials in .env")
            self.s3 = None

    def upload_photo(
        self,
        file: BinaryIO,
        filename: str,
        user_id: int,
        content_type: str = "image/jpeg"
    ) -> Tuple[str, str]:
        """
        Upload photo to S3

        Args:
            file: File object or bytes
            filename: Original filename
            user_id: User ID for organizing files
            content_type: MIME type

        Returns:
            Tuple of (s3_key, s3_url)
        """
        if self.s3 is None:
            raise RuntimeError("S3 client not initialized")

        try:
            # Generate unique filename
            ext = filename.split('.')[-1] if '.' in filename else 'jpg'
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            s3_key = f"uploads/user_{user_id}/{timestamp}_{unique_id}.{ext}"

            # Upload to S3
            self.s3.upload_fileobj(
                file,
                self.bucket,
                s3_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'ACL': 'private'  # Private by default
                }
            )

            # Generate URL
            s3_url = f"https://{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"

            return s3_key, s3_url

        except Exception as e:
            print(f"Error uploading to S3: {e}")
            raise

    def download_to_temp(self, s3_key: str) -> str:
        """
        Download file from S3 to temporary local file

        Args:
            s3_key: S3 object key

        Returns:
            Local file path
        """
        if self.s3 is None:
            raise RuntimeError("S3 client not initialized")

        try:
            # Create temp path
            local_path = f"/tmp/{os.path.basename(s3_key)}"

            # Download
            self.s3.download_file(self.bucket, s3_key, local_path)

            return local_path

        except Exception as e:
            print(f"Error downloading from S3: {e}")
            raise

    def get_presigned_url(
        self,
        s3_key: str,
        expiration: int = 3600
    ) -> str:
        """
        Generate presigned URL for temporary access

        Args:
            s3_key: S3 object key
            expiration: URL expiration time in seconds (default 1 hour)

        Returns:
            Presigned URL
        """
        if self.s3 is None:
            raise RuntimeError("S3 client not initialized")

        try:
            url = self.s3.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )

            return url

        except Exception as e:
            print(f"Error generating presigned URL: {e}")
            raise

    def delete_file(self, s3_key: str) -> bool:
        """
        Delete file from S3

        Args:
            s3_key: S3 object key

        Returns:
            True if successful
        """
        if self.s3 is None:
            raise RuntimeError("S3 client not initialized")

        try:
            self.s3.delete_object(
                Bucket=self.bucket,
                Key=s3_key
            )
            return True

        except Exception as e:
            print(f"Error deleting from S3: {e}")
            return False

    def upload_visualization(
        self,
        file_path: str,
        analysis_id: int
    ) -> Tuple[str, str]:
        """
        Upload analysis visualization image

        Args:
            file_path: Local file path
            analysis_id: Analysis ID

        Returns:
            Tuple of (s3_key, s3_url)
        """
        if self.s3 is None:
            raise RuntimeError("S3 client not initialized")

        try:
            # Generate key
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            s3_key = f"visualizations/analysis_{analysis_id}/{timestamp}_preview.jpg"

            # Upload
            self.s3.upload_file(
                file_path,
                self.bucket,
                s3_key,
                ExtraArgs={
                    'ContentType': 'image/jpeg',
                    'ACL': 'private'
                }
            )

            # Generate URL
            s3_url = f"https://{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"

            return s3_key, s3_url

        except Exception as e:
            print(f"Error uploading visualization: {e}")
            raise

    def test_connection(self) -> bool:
        """
        Test S3 connection

        Returns:
            True if connected, False otherwise
        """
        if self.s3 is None:
            return False

        try:
            # Try to list buckets
            self.s3.head_bucket(Bucket=self.bucket)
            print(f"✅ S3 bucket accessible: {self.bucket}")
            return True

        except Exception as e:
            print(f"❌ S3 connection test failed: {e}")
            return False
