"""
Test script for backend services

Run this to test if all services are configured correctly
"""
import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.measurement_service import MeasurementService
from app.services.roboflow_service import RoboflowService
from app.services.s3_service import S3Service


def test_measurement_service():
    """Test measurement service"""
    print("\n" + "="*60)
    print("🔬 Testing Measurement Service")
    print("="*60)

    service = MeasurementService()

    # Test pixel to mm conversion
    coin_diameter_px = 200.0
    ratio = service.calculate_pixel_to_mm(coin_diameter_px)

    print(f"✅ Pixel to MM conversion:")
    print(f"   Coin diameter: {coin_diameter_px}px")
    print(f"   Expected: {service.coin_diameter_mm}mm")
    print(f"   Ratio: {ratio:.4f} mm/px")

    # Test polygon measurements
    polygon = [[0, 0], [100, 0], [100, 50], [0, 50]]
    measurements = service.polygon_to_measurements(polygon, ratio)

    if measurements:
        print(f"\n✅ Polygon measurements:")
        print(f"   Width: {measurements['width_mm']:.2f}mm ({measurements['width_px']:.0f}px)")
        print(f"   Height: {measurements['height_mm']:.2f}mm ({measurements['height_px']:.0f}px)")
        print(f"   Area: {measurements['area_mm2']:.2f}mm²")

    print("\n✅ Measurement Service: OK")


def test_roboflow_service():
    """Test Roboflow service"""
    print("\n" + "="*60)
    print("🤖 Testing Roboflow Service")
    print("="*60)

    try:
        service = RoboflowService()

        if service.test_connection():
            print("✅ Roboflow Service: Connected")
            print(f"   Project: {service.project_name}")
            print(f"   Version: {service.version}")
        else:
            print("❌ Roboflow Service: Connection failed")
            print("   Check your ROBOFLOW_API_KEY in .env")

    except Exception as e:
        print(f"❌ Roboflow Service Error: {e}")
        print("   Make sure you have:")
        print("   1. Created .env file (cp .env.example .env)")
        print("   2. Added your ROBOFLOW_API_KEY")
        print("   3. Set correct ROBOFLOW_PROJECT name")


def test_s3_service():
    """Test S3 service"""
    print("\n" + "="*60)
    print("☁️  Testing S3 Service")
    print("="*60)

    try:
        service = S3Service()

        if service.test_connection():
            print("✅ S3 Service: Connected")
            print(f"   Bucket: {service.bucket}")
        else:
            print("❌ S3 Service: Connection failed")
            print("   Check your AWS credentials in .env")

    except Exception as e:
        print(f"❌ S3 Service Error: {e}")
        print("   Make sure you have:")
        print("   1. AWS_ACCESS_KEY_ID in .env")
        print("   2. AWS_SECRET_ACCESS_KEY in .env")
        print("   3. S3_BUCKET_NAME created in AWS")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 AI NAIL MEASUREMENT - SERVICE TESTS")
    print("="*60)

    # Test measurement service (always works, no credentials needed)
    test_measurement_service()

    # Test Roboflow (requires API key)
    test_roboflow_service()

    # Test S3 (requires AWS credentials)
    test_s3_service()

    print("\n" + "="*60)
    print("✅ Tests completed!")
    print("="*60)
    print("\nNext steps:")
    print("1. If services failed, update your .env file")
    print("2. Take 20-30 test photos (nail polish + 1 TL coin)")
    print("3. Upload to Roboflow and start annotation")
    print("4. Train your first model")
    print("\n📖 See SETUP_CHECKLIST.md for detailed steps\n")


if __name__ == "__main__":
    main()
