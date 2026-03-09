"""Script para grabar flujos de usuario manualmente"""
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Cargar .env
load_dotenv(Path(__file__).parent / '.env')
sys.path.insert(0, str(Path(__file__).parent))

from agents.login_agent import LoginAgent
from agents.flow_recorder import FlowRecorder
from config.settings import SSO_CONFIG, BROWSER_CONFIG

def main():
    print("="*80)
    print("🎬 FLOW RECORDER - Grabación de Flujos")
    print("="*80)
    print("\n📝 Instrucciones:")
    print("   1. El navegador se abrirá y hará login automáticamente")
    print("   2. Navega manualmente por la aplicación")
    print("   3. Presiona Enter en esta consola cuando termines")
    print("   4. Los flujos se guardarán automáticamente\n")
    
    input("Presiona Enter para comenzar...")
    
    # Login
    print("\n🔐 Autenticando...")
    login = LoginAgent(
        SSO_CONFIG['email'],
        SSO_CONFIG['password'],
        headless=False  # Siempre visible en modo grabación
    )
    
    auth_result = login.authenticate()
    
    if not auth_result.get('success'):
        print(f"❌ Error en autenticación: {auth_result.get('error')}")
        return
    
    print("✅ Autenticación exitosa")
    
    page = auth_result['page']
    
    # Iniciar grabación
    recorder = FlowRecorder(page)
    recorder.start_recording()
    
    print("\n" + "="*80)
    print("🎥 GRABACIÓN ACTIVA")
    print("="*80)
    print("\n✅ Navega por la aplicación normalmente")
    print("   - Todas tus acciones serán grabadas")
    print("   - Todas las llamadas API serán capturadas")
    print("\n⏸️  Presiona Enter cuando termines de navegar...\n")
    
    input()
    
    # Guardar grabación
    print("\n💾 Guardando flujos...")
    output_path = recorder.save_recording()
    
    print("\n" + "="*80)
    print("✅ GRABACIÓN COMPLETADA")
    print("="*80)
    print(f"\n📄 Archivo generado: {output_path}")
    print("\n🚀 Ahora puedes ejecutar el análisis con:")
    print("   python main.py https://pre-intranet.2bcore.com.mx/new-opportunity --use-recorded\n")
    
    # Cerrar navegador
    try:
        page.close()
        auth_result['context'].close()
        auth_result['browser'].close()
        auth_result['playwright'].stop()
    except:
        pass

if __name__ == "__main__":
    main()
