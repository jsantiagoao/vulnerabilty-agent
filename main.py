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
from agents.aggressive_crawler import AggressiveCrawler
from agents.frontend_tester import FrontendSecurityTester
from config.settings import SSO_CONFIG, BROWSER_CONFIG, CRAWLER_CONFIG
from utils.helpers import setup_logger, create_evidence_folder

logger = setup_logger(__name__, 'pentest_agent.log')

class AIPentestAgent:
    """Agente principal de pentesting automatizado"""
    
    def __init__(self, target_url: str, email: str = None, password: str = None, aggressive: bool = False, use_recorded: bool = False):
        self.target_url = target_url
        self.email = email
        self.password = password
        self.aggressive = aggressive
        self.use_recorded = use_recorded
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
        self.results['start_time'] = start_time  # Guardar para métricas
        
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
            
            # Fase 2.5: Pruebas de Frontend
            logger.info("\n" + "="*80)
            logger.info("FASE 2.5: PRUEBAS DE SEGURIDAD FRONTEND")
            logger.info("="*80)
            frontend_results = self._test_frontend_pages(auth_result, crawl_data)
            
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
            analysis = self._analyze_vulnerabilities(scan_results, frontend_results)
            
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
        page = auth_result.get('page')
        
        # Navegar a la URL objetivo
        try:
            if self.target_url not in page.url:
                logger.info(f"Navegando a URL objetivo: {self.target_url}")
                page.goto(self.target_url, wait_until='domcontentloaded', timeout=90000)
                time.sleep(2)
        except Exception as e:
            logger.warning(f"Timeout navegando, usando URL actual: {page.url}")
        
        # Modo con flujos grabados - SOLO USAR APIs
        if self.use_recorded:
            logger.info("📼 Usando APIs de flujos grabados")
            import json
            try:
                with open('config/recorded_flows.json', 'r', encoding='utf-8') as f:
                    recorded = json.load(f)
                
                api_calls = recorded.get('api_calls', [])
                logger.info(f"✅ APIs cargadas desde grabación: {len(api_calls)}")
                
                # Mostrar APIs que se van a probar
                unique_urls = set()
                for api in api_calls:
                    url = api.get('url', '')
                    method = api.get('method', 'GET')
                    unique_urls.add(f"{method} {url}")
                
                logger.info("📡 Endpoints a probar:")
                for i, endpoint in enumerate(list(unique_urls)[:20], 1):
                    logger.info(f"   [{i}] {endpoint}")
                
                # Extraer URLs de páginas frontend (sin /api/)
                frontend_pages = recorded.get('visited_pages', [])
                if not frontend_pages:
                    # Fallback: usar URL base
                    frontend_pages = [self.target_url]
                
                logger.info(f"📍 Páginas frontend grabadas: {len(frontend_pages)}")
                for i, page_url in enumerate(frontend_pages[:10], 1):
                    logger.info(f"   [{i}] {page_url}")
                
                crawl_data = {
                    'visited_urls': frontend_pages,  # URLs de frontend
                    'forms': [],
                    'total_pages': len(frontend_pages),
                    'recorded_apis': api_calls
                }
                
            except FileNotFoundError:
                logger.warning("⚠️ No se encontró recorded_flows.json, usando crawler normal")
                self.use_recorded = False
        
        # Modo agresivo
        if self.aggressive and not self.use_recorded:
            logger.info("🔥 Modo AGRESIVO activado")
            aggressive = AggressiveCrawler(page)
            aggressive_data = aggressive.crawl_aggressive(max_interactions=30)
            
            crawl_data = {
                'visited_urls': [self.target_url],
                'forms': [],
                'total_pages': 1,
                'aggressive_apis': aggressive_data['apis']
            }
            logger.info(f"✅ Crawler agresivo: {len(aggressive_data['apis'])} APIs descubiertas")
        
        # Modo normal
        if not self.aggressive and not self.use_recorded:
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
    
    def _test_frontend_pages(self, auth_result, crawl_data):
        """Fase de pruebas de frontend"""
        page = auth_result.get('page')
        frontend_tester = FrontendSecurityTester(page)
        
        all_frontend_vulns = []
        visited_urls = crawl_data.get('visited_urls', [])
        
        # Filtrar solo URLs de páginas (no APIs)
        frontend_urls = []
        for url in visited_urls:
            # Excluir URLs de API
            if isinstance(url, str) and '/api/' not in url and not url.startswith('POST') and not url.startswith('GET'):
                frontend_urls.append(url)
        
        if not frontend_urls:
            logger.warning("No se encontraron URLs de frontend para probar")
            return []
        
        logger.info(f"Probando seguridad frontend en {len(frontend_urls)} páginas")
        
        for url in frontend_urls[:10]:  # Limitar a 10 páginas
            try:
                logger.info(f"  Probando: {url}")
                page.goto(url, timeout=30000)
                time.sleep(1)
                
                # Ejecutar todas las pruebas frontend
                vulns = frontend_tester.run_all_tests(url)
                
                if vulns:
                    all_frontend_vulns.extend(vulns)
                    
            except Exception as e:
                logger.warning(f"Error probando frontend en {url}: {str(e)}")
                continue
        
        logger.info(f"✅ Pruebas frontend completadas: {len(all_frontend_vulns)} vulnerabilidades encontradas")
        
        self.results['frontend_vulnerabilities'] = all_frontend_vulns
        return all_frontend_vulns
    
    def _discover_apis(self, auth_result):
        """Fase de descubrimiento de APIs"""
        page = auth_result.get('page')
        
        # Si usamos flujos grabados, ya tenemos las APIs
        if self.use_recorded and self.results.get('crawl', {}).get('recorded_apis'):
            recorded_apis = self.results['crawl']['recorded_apis']
            
            # Eliminar duplicados por URL y método
            unique_apis = {}
            for api in recorded_apis:
                key = f"{api['method']} {api['url']}"
                if key not in unique_apis:
                    unique_apis[key] = api
            
            unique_api_list = list(unique_apis.values())
            
            api_data = {
                'api_calls': unique_api_list,
                'total_calls': len(unique_api_list),
                'unique_endpoints': list(set([api['url'] for api in unique_api_list]))
            }
            
            logger.info(f"✅ Usando APIs de grabación: {len(recorded_apis)} llamadas, {len(unique_api_list)} únicas")
            logger.info(f"📡 Endpoints únicos: {len(api_data['unique_endpoints'])}")
            
            self.results['apis'] = api_data
            return api_data
        
        # Descubrimiento normal de APIs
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
    
    def _analyze_vulnerabilities(self, scan_results, frontend_results=[]):
        """Fase de análisis"""
        analyzer = VulnerabilityAnalyzer()
        analysis = analyzer.analyze_results(scan_results)
        
        # Agregar vulnerabilidades de frontend
        if frontend_results:
            for vuln in frontend_results:
                analysis['vulnerabilities'].append({
                    'id': len(analysis['vulnerabilities']) + 1,
                    'type': vuln.get('type', 'UNKNOWN'),
                    'category': 'FRONTEND',
                    'severity': vuln.get('severity', 'MEDIUM'),
                    'endpoint': vuln.get('url', 'N/A'),
                    'description': vuln.get('description', 'Vulnerabilidad de frontend detectada'),
                    'payload': vuln.get('payload', ''),
                    'remediation': vuln.get('description', 'Revisar y corregir vulnerabilidad'),
                    'impact': 'Vulnerabilidad en el cliente que puede comprometer la seguridad',
                    'evidence': vuln,
                    'cvss_score': self._get_cvss_for_severity(vuln.get('severity', 'MEDIUM'))
                })
            
            # Actualizar contadores
            analysis['total_vulnerabilities'] = len(analysis['vulnerabilities'])
            analysis['critical_count'] = sum(1 for v in analysis['vulnerabilities'] if v['severity'] == 'CRITICAL')
            analysis['high_count'] = sum(1 for v in analysis['vulnerabilities'] if v['severity'] == 'HIGH')
            analysis['medium_count'] = sum(1 for v in analysis['vulnerabilities'] if v['severity'] == 'MEDIUM')
            analysis['low_count'] = sum(1 for v in analysis['vulnerabilities'] if v['severity'] == 'LOW')
        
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
    
    def _get_cvss_for_severity(self, severity: str) -> float:
        """Obtiene CVSS score por severidad"""
        scores = {
            'CRITICAL': 9.5,
            'HIGH': 7.5,
            'MEDIUM': 5.0,
            'LOW': 3.0,
            'INFO': 0.0
        }
        return scores.get(severity, 5.0)
    
    def _generate_report(self, analysis, test_cases):
        """Fase de generación de reporte"""
        generator = ReportGenerator('reports')
        
        # Calcular métricas de ejecución
        end_time = datetime.now()
        start_time = self.results.get('start_time', end_time)
        duration = (end_time - start_time).total_seconds()
        
        metrics = {
            'execution_date': end_time.strftime('%Y-%m-%d'),
            'start_time': start_time.strftime('%H:%M:%S'),
            'end_time': end_time.strftime('%H:%M:%S'),
            'execution_time': f"{int(duration // 60)} min {int(duration % 60)} seg",
            'modules_tested': len(set([tc.get('category', 'UNKNOWN') for tc in test_cases])),
            'screenshots': len([f for f in Path(self.evidence_folder).rglob('*.png')]) if self.evidence_folder else 0,
            'total_tests': len(test_cases)
        }
        
        report_data = {
            **analysis,
            'test_cases': test_cases
        }
        
        reports = generator.generate_report(report_data, self.target_url, metrics)
        
        logger.info(f"✅ Reporte HTML generado: {reports['html']}")
        logger.info(f"✅ Reporte PDF generado: {reports['pdf']}")
        
        return reports['html']  # Retornar HTML para compatibilidad
    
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
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Pentest Agent')
    parser.add_argument('url', help='URL objetivo')
    parser.add_argument('--aggressive', action='store_true', help='Modo crawler agresivo')
    parser.add_argument('--use-recorded', action='store_true', help='Usar flujos grabados previamente')
    
    args = parser.parse_args()
    
    print("="*80)
    print("🛡️  AI PENTEST AGENT - Sistema de Pentesting Automatizado")
    print("="*80)
    print(f"Target: {args.url}")
    if args.aggressive:
        print("Mode: 🔥 AGGRESSIVE")
    if args.use_recorded:
        print("Mode: 📼 RECORDED FLOWS")
    print("="*80)
    
    agent = AIPentestAgent(args.url, aggressive=args.aggressive, use_recorded=args.use_recorded)
    agent.run()

if __name__ == "__main__":
    main()
