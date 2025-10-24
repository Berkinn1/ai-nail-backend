"""
Fotoğrafları Roboflow'a upload et
"""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from roboflow import Roboflow

print("\n" + "="*60)
print("📤 ROBOFLOW'A FOTOĞRAF YÜKLEME")
print("="*60)

# Config
api_key = os.getenv("ROBOFLOW_API_KEY")
workspace_name = os.getenv("ROBOFLOW_WORKSPACE")
project_name = os.getenv("ROBOFLOW_PROJECT")

# Fotoğraf klasörü - backend içinde
photos_dir = Path(__file__).parent / "dataset" / "raw" / "batch-1"

print(f"\n📁 Fotoğraf klasörü: {photos_dir}")
print(f"🎯 Hedef proje: {workspace_name}/{project_name}")

# Fotoğrafları bul
photo_files = list(photos_dir.glob("*.jpeg")) + list(photos_dir.glob("*.jpg")) + list(photos_dir.glob("*.png"))
print(f"\n✅ {len(photo_files)} fotoğraf bulundu")

if len(photo_files) == 0:
    print("❌ Fotoğraf bulunamadı!")
    print(f"   Klasör: {photos_dir.absolute()}")
    exit(1)

# Roboflow'a bağlan
print("\n📡 Roboflow'a bağlanılıyor...")
rf = Roboflow(api_key=api_key)
workspace = rf.workspace()
project = workspace.project(project_name)

print(f"✅ Proje yüklendi: {project.name}")

# Upload
print(f"\n📤 Upload başlıyor...")
print(f"   (Her fotoğraf ~2-5 saniye sürer)")

uploaded = 0
failed = 0

for i, photo_path in enumerate(photo_files, 1):
    try:
        print(f"\n[{i}/{len(photo_files)}] {photo_path.name}")

        # Upload
        project.upload(
            image_path=str(photo_path.absolute()),
            split="train",  # train split'e ekle
            num_retry_uploads=3
        )

        uploaded += 1
        print(f"   ✅ Yüklendi")

    except Exception as e:
        failed += 1
        print(f"   ❌ Hata: {e}")

# Özet
print("\n" + "="*60)
print("📊 ÖZET")
print("="*60)
print(f"✅ Başarılı: {uploaded}")
print(f"❌ Başarısız: {failed}")
print(f"📁 Toplam: {len(photo_files)}")

if uploaded > 0:
    print("\n🎉 Upload tamamlandı!")
    print(f"\n🔗 Roboflow'da görüntüle:")
    print(f"   https://app.roboflow.com/{workspace_name}/{project_name}")
    print("\n📝 Sonraki adım: Annotation (SAM2 ile)")
    print("   1. Roboflow'da projeyi aç")
    print("   2. 'Annotate' sekmesine git")
    print("   3. Her tırnak için SAM2 ile işaretle")
    print("   4. Para için de işaretle (class: coin-1tl)")

print("\n" + "="*60 + "\n")
