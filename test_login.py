"""Script de prueba rápida del login"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from agents.login_agent import LoginAgent

def test_login():
    print("="*80)
    print("🧪 PRUEBA DE AUTENTICACIÓN SSO")
    print("="*80)
    
    email = "santiago.aguillon@2bcore.com"
    password = "-L48*1HwRR13b"
    
    print(f"\n📧 Email: {email}")
    print(f"🔒 Password: {'*' * len(password)}")
    print("\n🚀 Iniciando autenticación...\n")
    
    agent = LoginAgent(email, password, headless=False)
    result = agent.authenticate()
    
    if result.get('success'):
        print("\n" + "="*80)
        print("✅ AUTENTICACIÓN EXITOSA")
        print("="*80)
        print(f"URL actual: {result.get('url')}")
        print(f"Cookies capturadas: {len(result.get('cookies', []))}")
        print("\n⏸️  Presiona Enter para cerrar el navegador...")
        input()
        
        # Limpiar
        if result.get('context'):
            result['context'].close()
        if result.get('browser'):
            result['browser'].close()
        if result.get('playwright'):
            result['playwright'].stop()
    else:
        print("\n" + "="*80)
        print("❌ ERROR EN AUTENTICACIÓN")
        print("="*80)
        print(f"Error: {result.get('error')}")

if __name__ == "__main__":
    test_login()
