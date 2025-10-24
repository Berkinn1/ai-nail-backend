"""
Roboflow model eğitimi - API ile
NOT: İlk version'ı web'den oluşturman lazım
Sonraki versiyonlar için bu scripti kullanabilirsin
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from roboflow import Roboflow

print("\n" + "="*60)
print("🤖 ROBOFLOW MODEL EĞİTİMİ")
print("="*60)

# Config
api_key = os.getenv("ROBOFLOW_API_KEY")
workspace_name = os.getenv("ROBOFLOW_WORKSPACE")
project_name = os.getenv("ROBOFLOW_PROJECT")

print(f"\n🎯 Proje: {workspace_name}/{project_name}")

try:
    # Bağlan
    print("\n📡 Roboflow'a bağlanılıyor...")
    rf = Roboflow(api_key=api_key)
    workspace = rf.workspace()
    project = workspace.project(project_name)

    print(f"✅ Proje yüklendi: {project.name}")

    # Mevcut versiyonları listele
    print(f"\n📊 Mevcut versiyonlar:")
    try:
        versions = project.versions()
        if versions:
            for v in versions:
                print(f"   - Version {v.version}: {v.name}")
        else:
            print("   ⚠️  Henüz version yok")
            print("\n💡 İlk version'ı web'den oluşturman gerekiyor:")
            print("   1. https://app.roboflow.com/nail/nail-segmentation-v1-zmlj7")
            print("   2. 'Versions' sekmesi")
            print("   3. 'Generate' butonu")
            print("   4. Augmentation ayarları")
            print("   5. Generate!")
            exit(0)

        # Son version'ı al
        latest_version = versions[-1]
        print(f"\n🎯 Son version: {latest_version.version}")

        # Model eğitimini başlat
        print(f"\n🚀 Model eğitimi başlatılıyor...")
        print(f"   Model: YOLOv8 Instance Segmentation")
        print(f"   Version: {latest_version.version}")

        # NOT: Roboflow Python SDK ile training başlatmak
        # premium feature olabilir. Web'den yapman daha kolay.

        print("\n⚠️  Model eğitimi için:")
        print(f"   1. https://app.roboflow.com/nail/nail-segmentation-v1-zmlj7/{latest_version.version}")
        print(f"   2. 'Train' sekmesi")
        print(f"   3. Model: YOLOv8 Instance Segmentation")
        print(f"   4. 'Start Training' butonu")

    except Exception as e:
        print(f"   Hata: {e}")

except Exception as e:
    print(f"\n❌ Hata: {e}")

print("\n" + "="*60 + "\n")
