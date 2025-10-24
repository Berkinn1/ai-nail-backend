"""
Simple FastAPI server for visual testing
"""
import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse

from app.services.roboflow_service import RoboflowService
from app.services.measurement_service import MeasurementService

# Create FastAPI app
app = FastAPI(title="AI Nail Measurement Test")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Initialize services
roboflow = RoboflowService()
measurement = MeasurementService()

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the test interface"""
    html_file = static_dir / "test_interface.html"
    if html_file.exists():
        return html_file.read_text()
    return "<h1>Test interface not found</h1>"

@app.post("/test/analyze")
async def analyze_photo(file: UploadFile = File(...)):
    """
    Analyze uploaded photo:
    1. Detect coin (OpenCV)
    2. Run AI prediction (Roboflow)
    3. Calculate measurements
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        print(f"\n{'='*60}")
        print(f"Analyzing: {file.filename}")
        print(f"{'='*60}")

        # 1. AI Prediction (Roboflow - both nails and coin)
        print("\n1. AI Prediction (Roboflow)...")
        prediction = roboflow.predict_nails(tmp_path, confidence=40)

        # Separate nails and coins
        nails = [p for p in prediction.get('predictions', [])
                 if p.get('class') == 'nail']
        coins = [p for p in prediction.get('predictions', [])
                 if p.get('class') in ['coin-1tl', 'coin']]

        print(f"   ✅ AI prediction tamamlandı!")
        print(f"   Tırnaklar: {len(nails)}, Paralar: {len(coins)}")

        # 2. Coin Detection (Use AI detection)
        print("\n2. Coin Detection...")

        if len(coins) == 0:
            # Fallback to OpenCV if AI didn't detect coin
            print("   ⚠️  AI parayı bulamadı, OpenCV deneniyor...")
            coin_detected, coin_diameter_px, (x, y, r) = measurement.detect_coin(tmp_path)

            if not coin_detected:
                return JSONResponse({
                    "success": False,
                    "error": "Para tespit edilemedi! Fotoğrafta 1 TL para görünür olmalı."
                })

            coin_circle = [int(x), int(y), int(r)]
            coin_polygon = None
            detection_method = "OpenCV (Fallback)"
        else:
            # Use AI detected coin
            coin = coins[0]  # Use first coin if multiple detected
            points = coin.get('points', [])
            coin_polygon = [[p['x'], p['y']] for p in points]

            # Calculate circle from polygon for visualization
            if coin_polygon:
                import numpy as np
                points_array = np.array(coin_polygon)
                x = int(np.mean(points_array[:, 0]))
                y = int(np.mean(points_array[:, 1]))

                # Calculate radius from polygon (average distance from center)
                distances = np.sqrt((points_array[:, 0] - x)**2 + (points_array[:, 1] - y)**2)
                r = int(np.mean(distances))

                coin_circle = [x, y, r]
                coin_diameter_px = r * 2
                detection_method = "Roboflow AI"
            else:
                return JSONResponse({
                    "success": False,
                    "error": "AI parayı tespit etti ama polygon verisi eksik."
                })

        px_to_mm = measurement.calculate_pixel_to_mm(coin_diameter_px)
        print(f"   ✅ Para tespit edildi! ({detection_method})")
        print(f"   Pozisyon: ({coin_circle[0]}, {coin_circle[1]}), Yarıçap: {coin_circle[2]}px")
        print(f"   Çap: {coin_diameter_px:.2f}px")
        print(f"   Oran: {px_to_mm:.4f} mm/px")

        # 3. Calculate Measurements
        print("\n3. Measurements...")
        nail_measurements = []

        for i, nail in enumerate(nails, 1):
            points = nail.get('points', [])
            if not points:
                continue

            # Convert to list format
            polygon = [[p['x'], p['y']] for p in points]

            # Calculate measurements
            measurements = measurement.polygon_to_measurements(polygon, px_to_mm)

            if measurements:
                nail_data = {
                    "nail_id": i,
                    "confidence": nail.get('confidence', 0),
                    "polygon": polygon,
                    "width_mm": measurements['width_mm'],
                    "height_mm": measurements['height_mm'],
                    "width_px": measurements['width_px'],
                    "height_px": measurements['height_px'],
                    "area_mm2": measurements['area_mm2']
                }
                nail_measurements.append(nail_data)

                print(f"\n   Tırnak {i}:")
                print(f"   ├─ Genişlik: {measurements['width_mm']:.2f} mm")
                print(f"   ├─ Yükseklik: {measurements['height_mm']:.2f} mm")
                print(f"   ├─ Alan: {measurements['area_mm2']:.2f} mm²")
                print(f"   └─ Güven: {nail.get('confidence', 0)*100:.1f}%")

        # Cleanup
        os.unlink(tmp_path)

        print(f"\n{'='*60}")
        print("✅ Analiz tamamlandı!")
        print(f"{'='*60}\n")

        # Return results
        return JSONResponse({
            "success": True,
            "coin_detected": True,
            "coin_diameter_px": coin_diameter_px,
            "coin_circle": coin_circle,
            "coin_polygon": coin_polygon,
            "coin_detection_method": detection_method,
            "px_to_mm": px_to_mm,
            "nails": nail_measurements,
            "ai_detected_coins": len(coins)
        })

    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()

        # Cleanup on error
        try:
            os.unlink(tmp_path)
        except:
            pass

        return JSONResponse({
            "success": False,
            "error": str(e)
        })

if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*60)
    print("🚀 AI NAIL MEASUREMENT - VISUAL TEST INTERFACE")
    print("="*60)
    print(f"\n✅ Server başlatılıyor...")
    print(f"\n📱 Arayüz: http://localhost:8001")
    print(f"📊 API: http://localhost:8001/test/analyze")
    print(f"\n💡 Tarayıcında http://localhost:8001 adresini aç!")
    print("\n" + "="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8001)
