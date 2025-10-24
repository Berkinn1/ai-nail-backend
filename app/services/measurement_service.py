"""
Coin detection and measurement calculation service
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from app.config import settings


class MeasurementService:
    """
    Service for coin detection and nail measurement calculations
    """

    def __init__(self):
        self.coin_diameter_mm = settings.COIN_DIAMETER_MM
        self.min_radius = settings.COIN_MIN_RADIUS_PX
        self.max_radius = settings.COIN_MAX_RADIUS_PX

    def detect_coin(
        self,
        image_path: str,
        dp: float = 1,
        min_dist: int = 100,
        param1: int = 50,
        param2: int = 30
    ) -> Tuple[bool, float, Tuple[int, int, int]]:
        """
        Detect 1 TL coin using Hough Circle Detection

        Args:
            image_path: Path to image file
            dp: Inverse ratio of accumulator resolution
            min_dist: Minimum distance between circle centers
            param1: Upper threshold for Canny edge detector
            param2: Accumulator threshold for circle detection

        Returns:
            Tuple of (detected, diameter_px, (x, y, radius))
            - detected: Boolean indicating if coin was found
            - diameter_px: Diameter in pixels
            - (x, y, radius): Circle parameters
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not read image: {image_path}")

            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Apply median blur to reduce noise
            gray = cv2.medianBlur(gray, 5)

            # Detect circles using Hough Circle Transform
            circles = cv2.HoughCircles(
                gray,
                cv2.HOUGH_GRADIENT,
                dp=dp,
                minDist=min_dist,
                param1=param1,
                param2=param2,
                minRadius=self.min_radius,
                maxRadius=self.max_radius
            )

            if circles is not None:
                circles = np.uint16(np.around(circles))

                # Get the largest circle (assume it's the coin)
                largest = max(circles[0], key=lambda c: c[2])
                x, y, r = largest

                diameter_px = float(r * 2)

                return True, diameter_px, (int(x), int(y), int(r))

            return False, 0.0, (0, 0, 0)

        except Exception as e:
            print(f"Error in coin detection: {e}")
            return False, 0.0, (0, 0, 0)

    def detect_coin_advanced(
        self,
        image_path: str,
        use_adaptive: bool = True
    ) -> Tuple[bool, float, Tuple[int, int, int]]:
        """
        Advanced coin detection with multiple strategies

        Tries multiple parameter combinations to find the best match
        """
        # Strategy 1: Standard parameters
        detected, diameter, circle = self.detect_coin(image_path)
        if detected and diameter > 0:
            return detected, diameter, circle

        # Strategy 2: More sensitive
        detected, diameter, circle = self.detect_coin(
            image_path,
            param1=30,
            param2=20
        )
        if detected and diameter > 0:
            return detected, diameter, circle

        # Strategy 3: Less sensitive
        detected, diameter, circle = self.detect_coin(
            image_path,
            param1=100,
            param2=50
        )
        if detected and diameter > 0:
            return detected, diameter, circle

        return False, 0.0, (0, 0, 0)

    def calculate_pixel_to_mm(self, coin_diameter_px: float) -> float:
        """
        Calculate pixel to millimeter ratio using coin diameter

        Args:
            coin_diameter_px: Coin diameter in pixels

        Returns:
            Pixel to mm ratio (mm per pixel)
        """
        if coin_diameter_px == 0:
            return 0.0

        return self.coin_diameter_mm / coin_diameter_px

    def polygon_to_measurements(
        self,
        polygon_points: List[List[float]],
        px_to_mm: float
    ) -> Optional[Dict]:
        """
        Calculate width and height from polygon points

        Args:
            polygon_points: List of [x, y] coordinates
            px_to_mm: Pixel to mm conversion ratio

        Returns:
            Dictionary with measurements or None if invalid input
            {
                "width_mm": float,
                "height_mm": float,
                "width_px": float,
                "height_px": float,
                "area_px": float,
                "area_mm2": float
            }
        """
        if not polygon_points or px_to_mm == 0:
            return None

        try:
            # Extract x and y coordinates
            xs = [p[0] if isinstance(p, list) else p['x'] for p in polygon_points]
            ys = [p[1] if isinstance(p, list) else p['y'] for p in polygon_points]

            # Calculate bounding box dimensions
            width_px = max(xs) - min(xs)
            height_px = max(ys) - min(ys)

            # Calculate area using polygon vertices
            area_px = self._calculate_polygon_area(polygon_points)

            # Convert to mm
            width_mm = width_px * px_to_mm
            height_mm = height_px * px_to_mm
            area_mm2 = area_px * (px_to_mm ** 2)

            return {
                "width_mm": round(width_mm, 2),
                "height_mm": round(height_mm, 2),
                "width_px": round(width_px, 2),
                "height_px": round(height_px, 2),
                "area_px": round(area_px, 2),
                "area_mm2": round(area_mm2, 2)
            }

        except Exception as e:
            print(f"Error calculating measurements: {e}")
            return None

    def _calculate_polygon_area(self, polygon_points: List) -> float:
        """
        Calculate area of polygon using Shoelace formula

        Args:
            polygon_points: List of [x, y] or {'x': x, 'y': y} points

        Returns:
            Area in square pixels
        """
        try:
            n = len(polygon_points)
            if n < 3:
                return 0.0

            # Extract coordinates
            xs = [p[0] if isinstance(p, list) else p['x'] for p in polygon_points]
            ys = [p[1] if isinstance(p, list) else p['y'] for p in polygon_points]

            # Shoelace formula
            area = 0.0
            for i in range(n):
                j = (i + 1) % n
                area += xs[i] * ys[j]
                area -= xs[j] * ys[i]

            return abs(area) / 2.0

        except Exception as e:
            print(f"Error calculating polygon area: {e}")
            return 0.0

    def visualize_coin_detection(
        self,
        image_path: str,
        output_path: str
    ) -> bool:
        """
        Visualize coin detection on image and save

        Args:
            image_path: Input image path
            output_path: Output image path

        Returns:
            True if successful, False otherwise
        """
        try:
            detected, diameter, (x, y, r) = self.detect_coin_advanced(image_path)

            if not detected:
                return False

            # Read image
            img = cv2.imread(image_path)

            # Draw circle
            cv2.circle(img, (x, y), r, (0, 255, 0), 3)
            cv2.circle(img, (x, y), 2, (0, 0, 255), 3)

            # Add text
            px_to_mm = self.calculate_pixel_to_mm(diameter)
            text = f"Coin: {diameter:.1f}px = {self.coin_diameter_mm}mm"
            text2 = f"Ratio: {px_to_mm:.4f} mm/px"

            cv2.putText(img, text, (x - r, y - r - 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(img, text2, (x - r, y - r - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # Save
            cv2.imwrite(output_path, img)
            return True

        except Exception as e:
            print(f"Error visualizing coin detection: {e}")
            return False

    def calculate_nail_dimensions(
        self,
        polygon_points: List[List[float]],
        px_to_mm: float
    ) -> Optional[Dict]:
        """
        Calculate detailed nail dimensions

        Returns more detailed measurements including aspect ratio
        """
        measurements = self.polygon_to_measurements(polygon_points, px_to_mm)

        if not measurements:
            return None

        # Calculate aspect ratio
        aspect_ratio = (measurements["width_mm"] / measurements["height_mm"]
                       if measurements["height_mm"] > 0 else 0)

        return {
            **measurements,
            "aspect_ratio": round(aspect_ratio, 2),
            "perimeter_estimate_mm": round(
                2 * (measurements["width_mm"] + measurements["height_mm"]), 2
            )
        }
