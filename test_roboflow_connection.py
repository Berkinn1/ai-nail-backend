"""
Basit Roboflow bağlantı testi
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

print("🔍 Roboflow Bağlantı Testi")
print("="*60)

# API key kontrolü
api_key = os.getenv("ROBOFLOW_API_KEY")
workspace_name = os.getenv("ROBOFLOW_WORKSPACE")

print(f"API Key: {api_key[:10]}..." if api_key else "❌ API Key yok")
print(f"Workspace: {workspace_name}")

try:
    from roboflow import Roboflow

    print("\n📡 Roboflow'a bağlanılıyor...")
    rf = Roboflow(api_key=api_key)

    print("✅ Bağlantı başarılı!")

    # Workspace'i al
    print(f"\n🔍 Workspace '{workspace_name}' kontrol ediliyor...")
    workspace = rf.workspace()

    print(f"✅ Workspace bulundu!")
    print(f"   URL: {workspace.url}")

    # Mevcut projeleri listele
    print(f"\n📋 Mevcut projeler:")
    try:
        projects = workspace.projects()
        if projects:
            for i, project in enumerate(projects, 1):
                print(f"   {i}. {project.name} (id: {project.id})")
        else:
            print("   ⚠️  Henüz proje yok")
            print("\n💡 Yapman gerekenler:")
            print("   1. https://app.roboflow.com adresine git")
            print("   2. 'Create New Project' tıkla")
            print("   3. Project Name: nail-segmentation-v1")
            print("   4. Project Type: Instance Segmentation")
            print("   5. Create!")
    except Exception as e:
        print(f"   ⚠️  Projeler listelenemedi: {e}")

except Exception as e:
    print(f"\n❌ Hata: {e}")
    print("\n🔧 Olası çözümler:")
    print("   1. .env dosyasını kontrol et")
    print("   2. API key doğru mu?")
    print("   3. 'pip install roboflow' çalıştırıldı mı?")

print("\n" + "="*60)
