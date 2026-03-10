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
from agents.scanner_agent import SecurityScannerAgent
from agents.evidence_collector import EvidenceCollector
from agents.vulnerability_analyzer import VulnerabilityAnalyzer
from agents.report_generator import ReportGenerator
from agents.aggressive_crawler import AggressiveCrawler
from agents.traffic_interceptor import TrafficInterceptor
from agents.api_test_generator import APITestGenerator
from agents.vulnerability_mapper import VulnerabilityMapper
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
        self.traffic_interceptor = None
        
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
            
            # Fase 0: Iniciar interceptación de tráfico
            logger.info("\n" + "="*80)
            logger.info("FASE 0: INICIAR INTERCEPTACIÓN DE TRÁFICO")
            logger.info("="*80)
            
            # Fase 1: Autenticación SSO
            logger.info("\n" + "="*80)
            logger.info("FASE 1: AUTENTICACIÓN SSO MICROSOFT")
            logger.info("="*80)
            auth_result = self._authenticate()
            
            # Iniciar interceptor después de autenticación
            self.traffic_interceptor = TrafficInterceptor(self.page, self.evidence_folder)
            self.traffic_interceptor.start_interception()
            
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
            
            # Capturar snapshots de páginas
            if self.traffic_interceptor:
                for url in crawl_data.get('visited_urls', [])[:10]:
                    try:
                        page.goto(url, timeout=30000)
                        time.sleep(1)
                        self.traffic_interceptor.capture_page_snapshot(url)
                    except:
                        pass
        
        self.results['crawl'] = crawl_data
        return crawl_data
    
    def _test_frontend_pages(self, auth_result, crawl_data):
        """Método deprecado - Las pruebas frontend ahora se ejecutan en scanner_agent"""
        logger.info("⚠️  Método deprecado: Las pruebas frontend están integradas en _get_frontend_additional_tests()")
        return []
    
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
        """Fase de generacion de pruebas"""
        backend_tests = []
        frontend_tests = []
        
        traffic_log_path = Path(self.evidence_folder) / 'traffic_log.json'
        
        # BACKEND: Pruebas para APIs capturadas
        if traffic_log_path.exists():
            logger.info("Generando pruebas para APIs (Backend)")
            api_gen = APITestGenerator(str(traffic_log_path))
            backend_tests = api_gen.generate_api_tests()
            logger.info(f"OK {len(backend_tests)} pruebas Backend generadas")
        
        # FRONTEND: Pruebas para rutas visitadas (sin /api/)
        visited_urls = crawl_data.get('visited_urls', [])
        frontend_urls = [url for url in visited_urls if isinstance(url, str) and '/api/' not in url]
        
        if frontend_urls:
            logger.info(f"Generando pruebas para Frontend ({len(frontend_urls)} rutas)")
            for url in frontend_urls:
                frontend_tests.append({
                    'type': 'SECURITY_HEADERS',
                    'category': 'A05:2021 - Security Misconfiguration',
                    'target': url,
                    'method': 'GET',
                    'severity': 'Medium',
                    'layer': 'frontend'
                })
                frontend_tests.append({
                    'type': 'CORS',
                    'category': 'A05:2021 - Security Misconfiguration',
                    'target': url,
                    'method': 'OPTIONS',
                    'severity': 'Medium',
                    'layer': 'frontend'
                })
            logger.info(f"OK {len(frontend_tests)} pruebas Frontend generadas")
        
        test_cases = backend_tests + frontend_tests
        
        unique_tests = {}
        for test in test_cases:
            key = f"{test.get('type')}_{test.get('target')}_{test.get('field', '')}"
            if key not in unique_tests:
                unique_tests[key] = test
        
        test_cases = list(unique_tests.values())
        logger.info(f"OK Total pruebas: {len(test_cases)} ({len(backend_tests)} Backend + {len(frontend_tests)} Frontend)")
        
        self.results['test_cases'] = test_cases
        return test_cases
    
    def _execute_scans(self, auth_result, test_cases):
        page = auth_result.get('page')
        
        frontend_tests = [t for t in test_cases if '/api/' not in t.get('target', '')]
        backend_tests = [t for t in test_cases if '/api/' in t.get('target', '')]
        
        frontend_tests.extend(self._get_frontend_additional_tests())
        backend_tests.extend(self._get_backend_additional_tests())
        
        # Agregar pruebas de infraestructura
        infra_tests = self._get_infrastructure_tests()
        
        all_tests = frontend_tests + backend_tests + infra_tests
        
        scanner = SecurityScannerAgent(page, auth_result['cookies'])
        evidence_collector = EvidenceCollector(self.evidence_folder, page)
        
        scan_results = scanner.execute_tests(all_tests)
        
        for i, result in enumerate(scan_results):
            if result.get('vulnerable'):
                try:
                    evidence = evidence_collector.collect_evidence(result, all_tests[i])
                    result['evidence'] = evidence
                except:
                    pass
        
        evidence_collector.save_summary(scan_results)
        
        logger.info(f"OK Escaneo: {len(frontend_tests)} Frontend + {len(backend_tests)} Backend + {len(infra_tests)} Infraestructura = {len(all_tests)} total")
        
        self.results['scan_results'] = scan_results
        return scan_results
    
    def _get_frontend_additional_tests(self):
        visited_urls = self.results.get('crawl', {}).get('visited_urls', [])
        frontend_urls = [url for url in visited_urls if isinstance(url, str) and '/api/' not in url]
        
        tests = []
        # Probar TODAS las URLs frontend encontradas (sin límite)
        for url in frontend_urls:
            tests.extend([
                {'type': 'XSS', 'target': url, 'method': 'GET', 'field': 'q', 'payload': '<script>alert(1)</script>', 'layer': 'frontend'},
                {'type': 'DOM_XSS', 'target': url, 'method': 'GET', 'field': 'q', 'payload': '#<img src=x onerror=alert(1)>', 'layer': 'frontend'},
                {'type': 'TEMPLATE_INJECTION', 'target': url, 'method': 'GET', 'field': 'q', 'payload': '{{7*7}}', 'layer': 'frontend'},
                {'type': 'CLICKJACKING', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'CSRF', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'COMPONENT_DETECTION', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'SENSITIVE_DATA_EXPOSURE', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'TOKEN_STORAGE', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'SECURE_COOKIES', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'DIRECTORY_LISTING', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'BACKUP_FILES', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'SERVER_INFO_DISCLOSURE', 'target': url, 'method': 'GET', 'layer': 'frontend'},
                {'type': 'HTTPS_ENFORCEMENT', 'target': url, 'method': 'GET', 'layer': 'frontend'}
            ])
        
        logger.info(f"OK {len(tests)} pruebas frontend generadas para {len(frontend_urls)} URLs")
        return tests
    
    def _get_backend_additional_tests(self):
        # Intentar cargar desde communication_inventory.json primero
        inventory_path = Path(self.evidence_folder) / 'communication_inventory.json'
        
        if inventory_path.exists():
            import json
            with open(inventory_path, 'r', encoding='utf-8') as f:
                inventory = json.load(f)
            
            # Usar endpoints únicos del inventario
            endpoints_dict = inventory.get('endpoints', {})
            api_calls = []
            for key, endpoint_data in endpoints_dict.items():
                if '/api/' in endpoint_data['url']:
                    api_calls.append({
                        'url': endpoint_data['url'],
                        'method': endpoint_data['method'],
                        'calls': endpoint_data['calls']  # Frecuencia de uso
                    })
            
            logger.info(f"📋 Usando inventario: {len(api_calls)} APIs únicas")
        else:
            # Fallback: usar api_data
            api_data = self.results.get('apis', {})
            api_calls = api_data.get('api_calls', [])
            logger.info(f"📋 Usando api_data: {len(api_calls)} APIs")
        
        tests = []
        # Probar TODAS las APIs encontradas (sin límite de 5)
        for api in api_calls:
            url = api.get('url', '')
            method = api.get('method', 'GET')
            
            tests.extend([
                {'type': 'SQL_INJECTION', 'target': url, 'method': method, 'field': 'id', 'payload': "1' OR '1'='1", 'layer': 'backend'},
                {'type': 'BLIND_SQL_INJECTION', 'target': url, 'method': method, 'payload': {'true': "1' AND '1'='1", 'false': "1' AND '1'='2"}, 'field': 'id', 'layer': 'backend'},
                {'type': 'XSS', 'target': url, 'method': method, 'field': 'q', 'payload': '<script>alert(1)</script>', 'layer': 'backend'},
                {'type': 'IDOR', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'AUTH_BYPASS', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'PATH_TRAVERSAL', 'target': url, 'method': method, 'field': 'file', 'payload': '../../../etc/passwd', 'layer': 'backend'},
                {'type': 'BUSINESS_LOGIC', 'target': url, 'method': method, 'payload': {'amount': -1000}, 'layer': 'backend'},
                {'type': 'MASS_ASSIGNMENT', 'target': url, 'method': method, 'payload': {'role': 'admin', 'isAdmin': True}, 'layer': 'backend'},
                {'type': 'SSRF', 'target': url, 'method': method, 'field': 'url', 'layer': 'backend'},
                {'type': 'OPEN_REDIRECT', 'target': url, 'method': method, 'field': 'redirect', 'payload': 'http://evil.com', 'layer': 'backend'},
                {'type': 'SECURITY_HEADERS', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'CORS', 'target': url, 'method': 'OPTIONS', 'layer': 'backend'},
                {'type': 'HOST_HEADER_INJECTION', 'target': url, 'method': method, 'payload': 'evil.com', 'layer': 'backend'},
                {'type': 'USER_ENUMERATION', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'SERVER_INFO_DISCLOSURE', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'COMPONENT_DETECTION', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'RATE_LIMITING', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'CSRF', 'target': url, 'method': method, 'layer': 'backend'},
                {'type': 'XXE', 'target': url, 'method': 'POST', 'payload': '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>', 'layer': 'backend'}
            ])
        return tests
    
    def _get_infrastructure_tests(self):
        """Genera pruebas de infraestructura para todas las URLs base"""
        visited_urls = self.results.get('crawl', {}).get('visited_urls', [])
        
        # Obtener URLs base únicas (sin rutas)
        from urllib.parse import urlparse
        base_urls = set()
        for url in visited_urls:
            if isinstance(url, str):
                parsed = urlparse(url)
                base_url = f"{parsed.scheme}://{parsed.netloc}"
                base_urls.add(base_url)
        
        tests = []
        for base_url in base_urls:
            tests.extend([
                {'type': 'DIRECTORY_LISTING', 'target': base_url + '/', 'method': 'GET', 'layer': 'infrastructure'},
                {'type': 'BACKUP_FILES', 'target': base_url + '/backup.zip', 'method': 'GET', 'layer': 'infrastructure'},
                {'type': 'HTTPS_ENFORCEMENT', 'target': base_url.replace('https://', 'http://'), 'method': 'GET', 'layer': 'infrastructure'}
            ])
        
        logger.info(f"OK {len(tests)} pruebas de infraestructura generadas para {len(base_urls)} dominios")
        return tests
    
    def _analyze_vulnerabilities(self, scan_results):
        """Fase de análisis"""
        # Mapear resultados del scanner a vulnerabilidades detalladas
        vuln_mapping = VulnerabilityMapper.map_results_to_vulnerabilities(
            scan_results,
            self.target_url
        )
        
        # Usar análisis estándar como base
        analyzer = VulnerabilityAnalyzer()
        analysis = analyzer.analyze_results(scan_results)
        
        # Reemplazar vulnerabilidades con las mapeadas (con detalles completos)
        analysis['frontend_vulnerabilities'] = vuln_mapping['frontend_vulnerabilities']
        analysis['backend_vulnerabilities'] = vuln_mapping['backend_vulnerabilities']
        analysis['frontend_critical'] = vuln_mapping['frontend_critical']
        analysis['frontend_high'] = vuln_mapping['frontend_high']
        analysis['backend_critical'] = vuln_mapping['backend_critical']
        analysis['backend_high'] = vuln_mapping['backend_high']
        analysis['total_vulnerabilities'] = vuln_mapping['total_vulnerabilities']
        analysis['critical_count'] = vuln_mapping['critical_count']
        analysis['high_count'] = vuln_mapping['high_count']
        analysis['medium_count'] = vuln_mapping['medium_count']
        analysis['low_count'] = vuln_mapping['low_count']
        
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
        # Guardar inventario de comunicación
        if self.traffic_interceptor:
            logger.info("\n" + "="*80)
            logger.info("GUARDANDO INVENTARIO DE COMUNICACIÓN")
            logger.info("="*80)
            self.traffic_interceptor.save_traffic_log()
            self.traffic_interceptor.save_page_snapshots()
            self.traffic_interceptor.generate_inventory_report()
        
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
