"""Script para grabar flujos de usuario manualmente con captura de tráfico"""
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Cargar .env
load_dotenv(Path(__file__).parent / '.env')
sys.path.insert(0, str(Path(__file__).parent))

from agents.login_agent import LoginAgent
from agents.flow_recorder import FlowRecorder
from agents.traffic_interceptor import TrafficInterceptor
from config.settings import SSO_CONFIG, BROWSER_CONFIG
from utils.helpers import create_evidence_folder

def main():
    print("="*80)
    print("🎬 FLOW RECORDER - Grabación de Flujos + Captura de Tráfico")
    print("="*80)
    print("\n📝 Instrucciones:")
    print("   1. El navegador se abrirá y hará login automáticamente")
    print("   2. Navega manualmente por la aplicación")
    print("   3. Se capturará TODO el tráfico HTTP")
    print("   4. Presiona Enter en esta consola cuando termines")
    print("   5. Los flujos y tráfico se guardarán automáticamente\n")
    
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
    
    # Crear carpeta de evidencias
    evidence_folder = create_evidence_folder('evidence', 'recording_traffic')
    print(f"📁 Carpeta de evidencias: {evidence_folder}")
    
    # Iniciar interceptor de tráfico
    print("\n🔍 Iniciando interceptación de tráfico...")
    interceptor = TrafficInterceptor(page, evidence_folder)
    interceptor.start_interception()
    print("✅ Interceptación activa")
    
    # Iniciar grabación
    recorder = FlowRecorder(page)
    recorder.start_recording()
    
    print("\n" + "="*80)
    print("🎥 GRABACIÓN ACTIVA")
    print("="*80)
    print("\n✅ Navega por la aplicación normalmente")
    print("   - Todas tus acciones serán grabadas")
    print("   - Todas las llamadas API serán capturadas")
    print("   - TODO el tráfico HTTP será registrado")
    print("\n⏸️  Presiona Enter cuando termines de navegar...\n")
    
    input()
    
    # Guardar grabación
    print("\n💾 Guardando flujos...")
    output_path = recorder.save_recording()
    
    # Guardar tráfico capturado
    print("\n💾 Guardando tráfico HTTP capturado...")
    interceptor.save_traffic_log()
    interceptor.save_page_snapshots()
    inventory_path = interceptor.generate_inventory_report()
    
    print("\n" + "="*80)
    print("✅ GRABACIÓN COMPLETADA")
    print("="*80)
    print(f"\n📄 Flujos grabados: {output_path}")
    print(f"📋 Inventario de comunicación: {inventory_path}")
    print(f"📁 Tráfico completo en: {evidence_folder}")
    print("\n📊 Archivos generados:")
    print(f"   ✅ {evidence_folder}/traffic_log.json")
    print(f"   ✅ {evidence_folder}/page_snapshots.json")
    print(f"   ✅ {evidence_folder}/communication_inventory.json")
    print(f"   ✅ {evidence_folder}/page_*.html")
    print(f"   ✅ config/recorded_flows.json")
    
    print("\n📊 RESUMEN DE CAPTURA:")
    print(f"   - Total requests: {len(interceptor.traffic_log)}")
    print(f"   - Páginas capturadas: {len(interceptor.page_snapshots)}")
    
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
