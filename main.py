"""
AI Pentest Agent - Sistema de Pentesting Automatizado
Autor: 2bcore Security Team
Descripción: Agente de IA para pruebas de seguridad automatizadas
"""

import sys
import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env ANTES de cualquier otro import del proyecto
load_dotenv(Path(__file__).parent / '.env')

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from agents.login_agent import LoginAgent
from agents.crawler_agent import CrawlerAgent
from agents.api_discovery_agent import APIDiscoveryAgent
from agents.test_generator import SecurityTestGenerator
from agents.scanner_agent import SecurityScannerAgent
from agents.evidence_collector import EvidenceCollector
from agents.vulnerability_analyzer import VulnerabilityAnalyzer
from agents.report_generator import ReportGenerator
from config.settings import SSO_CONFIG, BROWSER_CONFIG, CRAWLER_CONFIG
from utils.helpers import setup_logger, create_evidence_folder

logger = setup_logger(__name__, 'pentest_agent.log')

class AIPentestAgent:
    """Agente principal de pentesting automatizado"""
    
    def __init__(self, target_url: str, email: str = None, password: str = None):
        self.target_url = target_url
        self.email = email
        self.password = password
        self.evidence_folder = None
        self.results = {}
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
    def run(self):
        """Ejecuta el flujo completo de pentesting"""
        logger.info("="*80)
        logger.info("🚀 AI PENTEST AGENT - INICIANDO ANÁLISIS DE SEGURIDAD")
        logger.info("="*80)
        logger.info(f"Target URL: {self.target_url}")
        logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        start_time = datetime.now()
        
        try:
            # Crear carpeta de evidencias
            self.evidence_folder = create_evidence_folder('evidence', self.target_url)
            logger.info(f"📁 Carpeta de evidencias: {self.evidence_folder}")
            
            # Fase 1: Autenticación SSO
            logger.info("\n" + "="*80)
            logger.info("FASE 1: AUTENTICACIÓN SSO MICROSOFT")
            logger.info("="*80)
            auth_result = self._authenticate()
            
            if not auth_result.get('success'):
                logger.error("❌ Error en autenticación. Abortando análisis.")
                return
            
            # Fase 2: Crawling y Descubrimiento
            logger.info("\n" + "="*80)
            logger.info("FASE 2: CRAWLING Y DESCUBRIMIENTO")
            logger.info("="*80)
            crawl_data = self._crawl_application(auth_result)
            
            # Fase 3: Descubrimiento de APIs
            logger.info("\n" + "="*80)
            logger.info("FASE 3: DESCUBRIMIENTO DE APIs")
            logger.info("="*80)
            api_data = self._discover_apis(auth_result)
            
            # Fase 4: Generación de Pruebas
            logger.info("\n" + "="*80)
            logger.info("FASE 4: GENERACIÓN DE CASOS DE PRUEBA")
            logger.info("="*80)
            test_cases = self._generate_tests(crawl_data, api_data)
            
            # Fase 5: Ejecución de Pruebas
            logger.info("\n" + "="*80)
            logger.info("FASE 5: EJECUCIÓN DE PRUEBAS DE SEGURIDAD")
            logger.info("="*80)
            scan_results = self._execute_scans(auth_result, test_cases)
            
            # Fase 6: Análisis de Vulnerabilidades
            logger.info("\n" + "="*80)
            logger.info("FASE 6: ANÁLISIS DE VULNERABILIDADES")
            logger.info("="*80)
            analysis = self._analyze_vulnerabilities(scan_results)
            
            # Fase 7: Generación de Reporte
            logger.info("\n" + "="*80)
            logger.info("FASE 7: GENERACIÓN DE REPORTE")
            logger.info("="*80)
            report_path = self._generate_report(analysis, test_cases)
            
            # Resumen final
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("\n" + "="*80)
            logger.info("✅ ANÁLISIS COMPLETADO EXITOSAMENTE")
            logger.info("="*80)
            logger.info(f"⏱️  Duración: {duration:.2f} segundos")
            logger.info(f"📊 Vulnerabilidades encontradas: {analysis['total_vulnerabilities']}")
            logger.info(f"🔴 Críticas: {analysis['critical_count']}")
            logger.info(f"🟠 Altas: {analysis['high_count']}")
            logger.info(f"🟡 Medias: {analysis['medium_count']}")
            logger.info(f"🟢 Bajas: {analysis['low_count']}")
            logger.info(f"📈 Security Score: {analysis['security_score']}/100")
            logger.info(f"📄 Reporte generado: {report_path}")
            logger.info("="*80)
            
            print(f"\n✅ Análisis completado. Reporte disponible en: {report_path}")
            
        except Exception as e:
            logger.error(f"❌ Error crítico en el análisis: {str(e)}", exc_info=True)
            raise
        finally:
            # Limpiar recursos del navegador
            self._cleanup()
    
    def _authenticate(self):
        """Fase de autenticación"""
        email = SSO_CONFIG.get('email') or self.email or input("Email SSO: ")
        password = SSO_CONFIG.get('password') or self.password or input("Password SSO: ")
        
        login_agent = LoginAgent(email, password, headless=BROWSER_CONFIG['headless'])
        result = login_agent.authenticate()
        
        if result.get('success'):
            logger.info("✅ Autenticación exitosa")
            self.results['auth'] = result
            # Guardar referencias para mantener el navegador abierto
            self.playwright = result.get('playwright')
            self.browser = result.get('browser')
            self.context = result.get('context')
            self.page = result.get('page')
        else:
            logger.error(f"❌ Error en autenticación: {result.get('error')}")
        
        return result
    
    def _crawl_application(self, auth_result):
        """Fase de crawling"""
        # Usar el page existente del auth_result
        page = auth_result.get('page')
        
        # Navegar a la URL objetivo si no estamos ahí
        try:
            if self.target_url not in page.url:
                logger.info(f"Navegando a URL objetivo: {self.target_url}")
                page.goto(self.target_url, wait_until='domcontentloaded', timeout=90000)
                time.sleep(2)
        except Exception as e:
            logger.warning(f"Timeout navegando, usando URL actual: {page.url}")
        
        crawler = CrawlerAgent(
            page, 
            self.target_url,
            max_depth=CRAWLER_CONFIG['max_depth'],
            max_pages=CRAWLER_CONFIG['max_pages']
        )
        
        crawl_data = crawler.crawl()
        
        logger.info(f"✅ Crawling completado: {crawl_data['total_pages']} páginas visitadas")
        logger.info(f"📝 Formularios encontrados: {len(crawl_data['forms'])}")
        
        self.results['crawl'] = crawl_data
        return crawl_data
    
    def _discover_apis(self, auth_result):
        """Fase de descubrimiento de APIs"""
        page = auth_result.get('page')
        
        api_agent = APIDiscoveryAgent(page)
        api_agent.start_interception()
        
        # Navegar por la aplicación para capturar APIs
        try:
            if self.target_url not in page.url:
                page.goto(self.target_url, wait_until='domcontentloaded', timeout=90000)
        except Exception as e:
            logger.warning(f"Timeout navegando a {self.target_url}, continuando con URL actual: {page.url}")
        
        time.sleep(5)  # Dar tiempo para capturar llamadas API
        
        api_data = api_agent.get_discovered_apis()
        
        logger.info(f"✅ APIs descubiertas: {api_data['total_calls']} llamadas")
        logger.info(f"📡 Endpoints únicos: {len(api_data['unique_endpoints'])}")
        
        self.results['apis'] = api_data
        return api_data
    
    def _generate_tests(self, crawl_data, api_data):
        """Fase de generación de pruebas"""
        generator = SecurityTestGenerator()
        
        test_cases = generator.generate_tests(
            endpoints=crawl_data.get('visited_urls', []),
            forms=crawl_data.get('forms', []),
            apis=api_data.get('api_calls', [])
        )
        
        # Agregar pruebas adicionales
        additional_tests = generator.generate_additional_tests(self.target_url)
        test_cases.extend(additional_tests)
        
        logger.info(f"✅ Casos de prueba generados: {len(test_cases)}")
        
        self.results['test_cases'] = test_cases
        return test_cases
    
    def _execute_scans(self, auth_result, test_cases):
        """Fase de ejecución de escaneos"""
        page = auth_result.get('page')
        
        scanner = SecurityScannerAgent(page, auth_result['cookies'])
        evidence_collector = EvidenceCollector(self.evidence_folder, page)
        
        scan_results = scanner.execute_tests(test_cases)
        
        # Recolectar evidencias
        for i, result in enumerate(scan_results):
            if result.get('vulnerable'):
                evidence = evidence_collector.collect_evidence(result, test_cases[i])
                result['evidence'] = evidence
        
        evidence_collector.save_summary(scan_results)
        
        logger.info(f"✅ Escaneo completado: {len(scan_results)} pruebas ejecutadas")
        
        self.results['scan_results'] = scan_results
        return scan_results
    
    def _analyze_vulnerabilities(self, scan_results):
        """Fase de análisis"""
        analyzer = VulnerabilityAnalyzer()
        analysis = analyzer.analyze_results(scan_results)
        
        # Generar recomendaciones
        recommendations = analyzer.generate_recommendations()
        analysis['recommendations'] = recommendations
        
        # Decisión de despliegue
        deployment_decision = analyzer.should_deploy_to_production()
        analysis['deployment_decision'] = deployment_decision
        
        logger.info(f"✅ Análisis completado")
        logger.info(f"🔍 Vulnerabilidades: {analysis['total_vulnerabilities']}")
        logger.info(f"📊 Security Score: {analysis['security_score']}/100")
        logger.info(f"🚀 Decisión: {deployment_decision['recommendation']}")
        
        self.results['analysis'] = analysis
        return analysis
    
    def _generate_report(self, analysis, test_cases):
        """Fase de generación de reporte"""
        generator = ReportGenerator('reports')
        
        report_data = {
            **analysis,
            'test_cases': test_cases,
            'metrics': {
                'total_tests': len(test_cases),
                'duration': '0',
                'pages_crawled': len(self.results.get('crawl', {}).get('visited_urls', []))
            }
        }
        
        report_path = generator.generate_report(report_data, self.target_url)
        
        logger.info(f"✅ Reporte generado: {report_path}")
        
        return report_path
    
    def _cleanup(self):
        """Limpia recursos del navegador"""
        try:
            logger.info("Limpiando recursos del navegador...")
            if self.page and not self.page.is_closed():
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info("✅ Recursos limpiados")
        except Exception as e:
            logger.warning(f"Error limpiando recursos: {str(e)}")

def main():
    """Función principal"""
    if len(sys.argv) < 2:
        print("❌ Error: URL objetivo requerida")
        print("Uso: python main.py <URL>")
        print("Ejemplo: python main.py https://pre-intranet.2bcore.com.mx/new-opportunity")
        sys.exit(1)
    
    target_url = sys.argv[1]
    
    print("="*80)
    print("🛡️  AI PENTEST AGENT - Sistema de Pentesting Automatizado")
    print("="*80)
    print(f"Target: {target_url}")
    print("="*80)
    
    agent = AIPentestAgent(target_url)
    agent.run()

if __name__ == "__main__":
    main()
