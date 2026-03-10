"""AI Pentest Agent - Versión con generador inteligente de pruebas"""
import sys
import os
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / '.env')
sys.path.insert(0, str(Path(__file__).parent))

from agents.login_agent import LoginAgent
from agents.crawler_agent import CrawlerAgent
from agents.api_discovery_agent import APIDiscoveryAgent
from agents.test_generator import SecurityTestGenerator
from agents.smart_test_generator import SmartTestGenerator
from agents.scanner_agent import SecurityScannerAgent
from agents.evidence_collector import EvidenceCollector
from agents.vulnerability_analyzer import VulnerabilityAnalyzer
from agents.report_generator import ReportGenerator
from agents.aggressive_crawler import AggressiveCrawler
from agents.frontend_tester import FrontendSecurityTester
from agents.traffic_interceptor import TrafficInterceptor
from config.settings import SSO_CONFIG, BROWSER_CONFIG, CRAWLER_CONFIG
from utils.helpers import setup_logger, create_evidence_folder

logger = setup_logger(__name__, 'pentest_agent.log')

class AIPentestAgent:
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
    
    def _generate_tests(self, crawl_data, api_data):
        """Genera pruebas usando inventario capturado"""
        test_cases = []
        
        inventory_path = Path(self.evidence_folder) / 'communication_inventory.json'
        if inventory_path.exists():
            logger.info("🧠 Usando generador inteligente basado en tráfico capturado")
            smart_gen = SmartTestGenerator(str(inventory_path))
            
            test_cases.extend(smart_gen.generate_tests_from_inventory())
            
            forms = crawl_data.get('forms', [])
            if forms:
                test_cases.extend(smart_gen.generate_form_tests(forms))
            
            endpoints = list(smart_gen.endpoints.values())
            if endpoints:
                test_cases.extend(smart_gen.generate_header_tests(endpoints))
                test_cases.extend(smart_gen.generate_auth_tests(endpoints))
        else:
            logger.info("📋 Usando generador estándar")
            generator = SecurityTestGenerator()
            test_cases = generator.generate_tests(
                endpoints=crawl_data.get('visited_urls', []),
                forms=crawl_data.get('forms', []),
                apis=api_data.get('api_calls', [])
            )
            additional_tests = generator.generate_additional_tests(self.target_url)
            test_cases.extend(additional_tests)
        
        logger.info(f"✅ Casos de prueba generados: {len(test_cases)}")
        self.results['test_cases'] = test_cases
        return test_cases
