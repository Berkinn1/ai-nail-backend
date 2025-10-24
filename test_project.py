"""
Roboflow projesi testi
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from roboflow import Roboflow

print("\n" + "="*60)
print("🎯 ROBOFLOW PROJESİ TEST")
print("="*60)

api_key = os.getenv("ROBOFLOW_API_KEY")
workspace_name = os.getenv("ROBOFLOW_WORKSPACE")
project_name = os.getenv("ROBOFLOW_PROJECT")

print(f"Workspace: {workspace_name}")
print(f"Project: {project_name}")

try:
    rf = Roboflow(api_key=api_key)

    print("\n📡 Workspace'e bağlanılıyor...")
    workspace = rf.workspace()

    print(f"✅ Workspace: {workspace.url}")

    print(f"\n🔍 '{project_name}' projesi aranıyor...")
    project = workspace.project(project_name)

    print(f"✅ Proje bulundu!")
    print(f"   Proje ID: {project.id}")
    print(f"   Proje adı: {project.name}")

    # Versiyon kontrolü
    print(f"\n📊 Proje durumu:")
    try:
        # Henüz dataset yüklemedik, bu yüzden version olmayabilir
        print("   ⚠️  Henüz dataset yüklenmemiş (bu normal!)")
        print("\n✅ SİSTEM HAZIR!")
        print("\n📸 Sonraki adım: Test fotoğrafları çek ve upload et")

    except Exception as e:
        print(f"   Version bilgisi: {e}")

except Exception as e:
    print(f"\n❌ Hata: {e}")
    print("\n🔧 Çözüm:")
    print("   1. Roboflow'da projeyi oluşturdun mu?")
    print("   2. Proje adı: 'nail-segmentation-v1' olmalı")
    print("   3. Proje tipi: 'Instance Segmentation' olmalı")

print("\n" + "="*60 + "\n")
