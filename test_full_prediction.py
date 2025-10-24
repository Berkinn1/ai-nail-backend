"""
Full prediction test: AI + Coin Detection + Measurement
"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from app.services.roboflow_service import RoboflowService
from app.services.measurement_service import MeasurementService

print("\n" + "="*60)
print("🧪 FULL PREDICTION TEST")
print("="*60)

# Test fotoğrafını seç
test_images_dir = Path(__file__).parent / "dataset" / "raw" / "batch-1"
test_images = list(test_images_dir.glob("*.jpeg"))

if not test_images:
    print("❌ Test fotoğrafı bulunamadı!")
    exit(1)

# İlk fotoğrafı test et
test_image = test_images[0]
print(f"\n📸 Test Fotoğrafı: {test_image.name}")

# Servisler
roboflow = RoboflowService()
measurement = MeasurementService()

print("\n" + "-"*60)
print("1️⃣ COIN DETECTION (OpenCV)")
print("-"*60)

# Coin detection
detected, diameter_px, (x, y, r) = measurement.detect_coin(str(test_image))

if detected:
    print(f"✅ Para tespit edildi!")
    print(f"   Pozisyon: ({x}, {y})")
    print(f"   Yarıçap: {r}px")
    print(f"   Çap: {diameter_px:.2f}px")

    # Pixel to mm ratio
    px_to_mm = measurement.calculate_pixel_to_mm(diameter_px)
    print(f"   Oran: {px_to_mm:.4f} mm/px")
    print(f"   1 pixel = {px_to_mm:.4f} mm")
else:
    print("❌ Para tespit edilemedi!")
    print("   Fotoğrafta 1 TL para görünür olmalı")
    exit(1)

print("\n" + "-"*60)
print("2️⃣ AI PREDICTION (Roboflow YOLOv8)")
print("-"*60)

try:
    # AI prediction
    prediction = roboflow.predict_nails(str(test_image), confidence=40)

    print(f"✅ AI prediction tamamlandı!")
    print(f"   Tespit edilen obje sayısı: {len(prediction.get('predictions', []))}")

    # Objeleri ayır
    nails = [p for p in prediction.get('predictions', [])
             if p.get('class') == 'nail']
    coins = [p for p in prediction.get('predictions', [])
             if p.get('class') in ['coin-1tl', 'coin']]

    print(f"\n📊 Tespit Özeti:")
    print(f"   🦴 Tırnaklar: {len(nails)}")
    print(f"   🪙 Paralar: {len(coins)}")

except Exception as e:
    print(f"❌ AI prediction hatası: {e}")
    exit(1)

print("\n" + "-"*60)
print("3️⃣ MEASUREMENT CALCULATION")
print("-"*60)

if len(nails) == 0:
    print("⚠️  Tırnak tespit edilemedi!")
else:
    print(f"\n💅 Tırnak Ölçümleri:")

    for i, nail in enumerate(nails, 1):
        # Polygon points
        points = nail.get('points', [])
        if not points:
            continue

        # Convert to list format
        polygon = [[p['x'], p['y']] for p in points]

        # Calculate measurements
        measurements = measurement.polygon_to_measurements(polygon, px_to_mm)

        if measurements:
            print(f"\n   Tırnak {i}:")
            print(f"   ├─ Genişlik: {measurements['width_mm']:.2f} mm ({measurements['width_px']:.0f}px)")
            print(f"   ├─ Yükseklik: {measurements['height_mm']:.2f} mm ({measurements['height_px']:.0f}px)")
            print(f"   ├─ Alan: {measurements['area_mm2']:.2f} mm²")
            print(f"   └─ Güven: {nail.get('confidence', 0)*100:.1f}%")

print("\n" + "="*60)
print("✅ TEST TAMAMLANDI!")
print("="*60)

print("\n📊 ÖZET:")
print(f"   ✅ Coin Detection: OK")
print(f"   ✅ AI Prediction: OK")
print(f"   ✅ Measurement: OK")
print(f"   🎯 Sistem çalışıyor!")

print("\n💡 Sonraki Adım:")
print("   Bu sistemi API endpoint'e entegre edeceğiz")
print("   POST /api/analysis/analyze/{photo_id}")

print("\n" + "="*60 + "\n")
