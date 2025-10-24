"""
Roboflow AI model integration service
"""
import os
from typing import Dict, List, Optional
from app.config import settings


class RoboflowService:
    """
    Service for interacting with Roboflow AI models
    """

    def __init__(self):
        """Initialize Roboflow connection"""
        try:
            from roboflow import Roboflow

            self.rf = Roboflow(api_key=settings.ROBOFLOW_API_KEY)
            self.workspace_name = settings.ROBOFLOW_WORKSPACE
            self.project_name = settings.ROBOFLOW_PROJECT
            self.version = settings.ROBOFLOW_VERSION

            # Get project and model
            self.workspace = self.rf.workspace()
            self.project = self.workspace.project(self.project_name)
            self.model = self.project.version(self.version).model

            print(f"✅ Roboflow connected: {self.project_name} v{self.version}")

        except Exception as e:
            print(f"❌ Roboflow initialization failed: {e}")
            print("⚠️  Please check your Roboflow credentials in .env")
            self.model = None

    def predict_nails(
        self,
        image_path: str,
        confidence: Optional[int] = None,
        overlap: Optional[int] = None
    ) -> Dict:
        """
        Predict nail segments from image using Roboflow model

        Args:
            image_path: Path to image file
            confidence: Confidence threshold (0-100), default from settings
            overlap: Overlap threshold (0-100), default from settings

        Returns:
            Dictionary with predictions in Roboflow format:
            {
                "predictions": [
                    {
                        "x": float,
                        "y": float,
                        "width": float,
                        "height": float,
                        "confidence": float,
                        "class": str,
                        "points": [{"x": float, "y": float}, ...]
                    }
                ],
                "image": {"width": int, "height": int}
            }
        """
        if self.model is None:
            raise RuntimeError("Roboflow model not initialized")

        # Use defaults if not provided
        if confidence is None:
            confidence = settings.DEFAULT_CONFIDENCE
        if overlap is None:
            overlap = settings.DEFAULT_OVERLAP

        try:
            # Run prediction
            # Note: Instance Segmentation models don't use overlap parameter
            prediction = self.model.predict(
                image_path,
                confidence=confidence
            )

            # Convert to JSON
            result = prediction.json()

            return result

        except Exception as e:
            print(f"Error in Roboflow prediction: {e}")
            raise

    def visualize_prediction(
        self,
        image_path: str,
        output_path: str,
        confidence: Optional[int] = None,
        overlap: Optional[int] = None
    ) -> str:
        """
        Visualize predictions on image and save

        Args:
            image_path: Input image path
            output_path: Output image path
            confidence: Confidence threshold
            overlap: Overlap threshold

        Returns:
            Path to saved visualization image
        """
        if self.model is None:
            raise RuntimeError("Roboflow model not initialized")

        # Use defaults if not provided
        if confidence is None:
            confidence = settings.DEFAULT_CONFIDENCE
        if overlap is None:
            overlap = settings.DEFAULT_OVERLAP

        try:
            # Run prediction with visualization
            prediction = self.model.predict(
                image_path,
                confidence=confidence,
                overlap=overlap
            )

            # Save visualization
            prediction.save(output_path)

            return output_path

        except Exception as e:
            print(f"Error visualizing prediction: {e}")
            raise

    def get_nail_predictions(
        self,
        image_path: str,
        confidence: Optional[int] = None
    ) -> List[Dict]:
        """
        Get only nail predictions (filter out coins)

        Args:
            image_path: Path to image
            confidence: Confidence threshold

        Returns:
            List of nail prediction dictionaries
        """
        result = self.predict_nails(image_path, confidence=confidence)

        # Filter only nail class predictions
        nails = [
            pred for pred in result.get("predictions", [])
            if pred.get("class") == "nail"
        ]

        return nails

    def get_coin_prediction(
        self,
        image_path: str,
        confidence: Optional[int] = None
    ) -> Optional[Dict]:
        """
        Get coin prediction (if model detects it)

        Args:
            image_path: Path to image
            confidence: Confidence threshold

        Returns:
            Coin prediction dictionary or None
        """
        result = self.predict_nails(image_path, confidence=confidence)

        # Find coin prediction
        coins = [
            pred for pred in result.get("predictions", [])
            if pred.get("class") in ["coin-1tl", "coin"]
        ]

        return coins[0] if coins else None

    def format_predictions_for_db(
        self,
        predictions: Dict
    ) -> Dict:
        """
        Format Roboflow predictions for database storage

        Extracts key information and formats polygon points

        Args:
            predictions: Raw Roboflow predictions

        Returns:
            Formatted predictions dictionary
        """
        formatted = {
            "image_size": predictions.get("image", {}),
            "prediction_count": len(predictions.get("predictions", [])),
            "nails": [],
            "coin": None
        }

        for pred in predictions.get("predictions", []):
            # Extract polygon points
            points = pred.get("points", [])

            # Convert points to simple list format
            polygon = [
                [p.get("x"), p.get("y")]
                for p in points
            ]

            item = {
                "class": pred.get("class"),
                "confidence": pred.get("confidence"),
                "polygon": polygon,
                "bbox": {
                    "x": pred.get("x"),
                    "y": pred.get("y"),
                    "width": pred.get("width"),
                    "height": pred.get("height")
                }
            }

            # Categorize by class
            if pred.get("class") == "nail":
                formatted["nails"].append(item)
            elif pred.get("class") in ["coin-1tl", "coin"]:
                formatted["coin"] = item

        return formatted

    def test_connection(self) -> bool:
        """
        Test if Roboflow connection is working

        Returns:
            True if connected, False otherwise
        """
        try:
            if self.model is None:
                return False

            # Try to get model info
            print(f"Model ID: {self.model.id}")
            print(f"Model Version: {self.model.version}")
            return True

        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
