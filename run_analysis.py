#!/usr/bin/env python3
"""
Script para ejecutar análisis completo de pentesting
Uso: python run_analysis.py https://example.com [--aggressive] [--use-recorded]
"""

import sys
import subprocess
import os
from pathlib import Path

def print_header(text):
    """Imprime encabezado"""
    print("\n" + "="*80)
    print(f"🛡️  {text}")
    print("="*80 + "\n")

def print_success(text):
    """Imprime mensaje de éxito"""
    print(f"✅ {text}")

def print_error(text):
    """Imprime mensaje de error"""
    print(f"❌ {text}")

def print_info(text):
    """Imprime mensaje de información"""
    print(f"ℹ️  {text}")

def check_python():
    """Verifica versión de Python"""
    if sys.version_info < (3, 8):
        print_error(f"Python 3.8+ requerido. Tienes {sys.version}")
        return False
    print_success(f"Python {sys.version.split()[0]} detectado")
    return True

def setup_venv():
    """Configura entorno virtual"""
    venv_path = Path("venv")
    
    if not venv_path.exists():
        print_info("Creando entorno virtual...")
        try:
            subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
            print_success("Entorno virtual creado")
        except subprocess.CalledProcessError:
            print_error("Error creando entorno virtual")
            return False
    else:
        print_success("Entorno virtual encontrado")
    
    return True

def install_dependencies():
    """Instala dependencias"""
    print_info("Verificando dependencias...")
    
    try:
        import playwright
        print_success("Dependencias ya instaladas")
        return True
    except ImportError:
        pass
    
    print_info("Instalando dependencias...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print_success("Dependencias instaladas")
    except subprocess.CalledProcessError:
        print_error("Error instalando dependencias")
        return False
    
    return True

def install_browsers():
    """Instala navegadores de Playwright"""
    print_info("Verificando navegadores de Playwright...")
    
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium
        print_success("Navegadores ya instalados")
        return True
    except:
        pass
    
    print_info("Instalando navegadores...")
    try:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        print_success("Navegadores instalados")
    except subprocess.CalledProcessError:
        print_error("Error instalando navegadores")
        return False
    
    return True

def run_analysis(url, args):
    """Ejecuta el análisis"""
    print_header("INICIANDO ANÁLISIS")
    
    cmd = [sys.executable, "main.py", url] + args
    
    print_info(f"Ejecutando: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode == 0
    except Exception as e:
        print_error(f"Error ejecutando análisis: {str(e)}")
        return False

def show_results():
    """Muestra ubicación de resultados"""
    print_header("ANÁLISIS COMPLETADO")
    
    print("📁 Resultados disponibles en:\n")
    
    results = [
        ("reports/security_report.html", "Reporte interactivo"),
        ("reports/security_report.pdf", "Reporte profesional"),
        ("evidence/communication_inventory.json", "Inventario de comunicación"),
        ("evidence/traffic_log.json", "Log de tráfico HTTP"),
        ("evidence/page_snapshots.json", "Snapshots de páginas"),
    ]
    
    for path, description in results:
        if Path(path).exists():
            print(f"  ✅ {path}")
            print(f"     └─ {description}\n")
        else:
            print(f"  ⚠️  {path} (no encontrado)\n")
    
    # Intentar abrir reporte HTML
    html_report = Path("reports/security_report.html")
    if html_report.exists():
        print_info("Abriendo reporte HTML...")
        try:
            if sys.platform == "win32":
                os.startfile(str(html_report))
            elif sys.platform == "darwin":
                subprocess.run(["open", str(html_report)])
            else:
                subprocess.run(["xdg-open", str(html_report)])
        except:
            print_info(f"Abre manualmente: {html_report.absolute()}")

def main():
    """Función principal"""
    print_header("AI PENTEST AGENT - EJECUTOR DE ANÁLISIS")
    
    # Verificar argumentos
    if len(sys.argv) < 2:
        print_error("Debes proporcionar una URL")
        print("\nUso:")
        print("  python run_analysis.py https://example.com")
        print("  python run_analysis.py https://example.com --aggressive")
        print("  python run_analysis.py https://example.com --use-recorded")
        sys.exit(1)
    
    url = sys.argv[1]
    args = sys.argv[2:]
    
    print(f"📍 URL objetivo: {url}")
    if args:
        print(f"🔧 Opciones: {' '.join(args)}")
    print()
    
    # Verificar Python
    if not check_python():
        sys.exit(1)
    
    # Configurar entorno
    print_header("CONFIGURANDO ENTORNO")
    
    if not setup_venv():
        sys.exit(1)
    
    if not install_dependencies():
        sys.exit(1)
    
    if not install_browsers():
        sys.exit(1)
    
    # Ejecutar análisis
    if not run_analysis(url, args):
        print_error("Error durante el análisis")
        sys.exit(1)
    
    # Mostrar resultados
    show_results()
    
    print_success("¡Análisis completado exitosamente!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Análisis cancelado por el usuario")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        sys.exit(1)
