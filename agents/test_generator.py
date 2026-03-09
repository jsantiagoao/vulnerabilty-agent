"""Generador de pruebas de seguridad basadas en OWASP Top 10"""
from typing import List, Dict
from config.settings import XSS_PAYLOADS, SQL_INJECTION_PAYLOADS, PATH_TRAVERSAL_PAYLOADS
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class SecurityTestGenerator:
    def __init__(self):
        self.test_cases: List[Dict] = []
        
    def generate_tests(self, endpoints: List[str], forms: List[Dict], apis: List[Dict]) -> List[Dict]:
        """Genera casos de prueba para todos los endpoints"""
        logger.info("Generando casos de prueba de seguridad OWASP Top 10")
        
        # Pruebas para formularios
        for form in forms:
            self._generate_form_tests(form)
        
        # Pruebas para APIs
        for api in apis:
            self._generate_api_tests(api)
        
        # Pruebas para endpoints
        for endpoint in endpoints:
            self._generate_endpoint_tests(endpoint)
        
        # Generar pruebas fijas OWASP Top 10 para cada endpoint
        for endpoint in endpoints[:5]:  # Limitar a 5 endpoints principales
            self._generate_owasp_top10_tests(endpoint)
        
        logger.info(f"Total de casos de prueba generados: {len(self.test_cases)}")
        return self.test_cases
    
    def _generate_form_tests(self, form: Dict):
        """Genera pruebas para formularios"""
        for input_field in form.get('inputs', []):
            if not input_field.get('name'):
                continue
            
            # XSS Tests
            for payload in XSS_PAYLOADS:
                self.test_cases.append({
                    'type': 'XSS',
                    'category': 'OWASP_A03_INJECTION',
                    'target': form['url'],
                    'method': form['method'],
                    'field': input_field['name'],
                    'payload': payload,
                    'severity': 'HIGH'
                })
            
            # SQL Injection Tests
            if input_field['type'] in ['text', 'search', 'email']:
                for payload in SQL_INJECTION_PAYLOADS:
                    self.test_cases.append({
                        'type': 'SQL_INJECTION',
                        'category': 'OWASP_A03_INJECTION',
                        'target': form['url'],
                        'method': form['method'],
                        'field': input_field['name'],
                        'payload': payload,
                        'severity': 'CRITICAL'
                    })
                
                # Blind SQL Injection
                self.test_cases.append({
                    'type': 'BLIND_SQL_INJECTION',
                    'category': 'OWASP_A03_INJECTION',
                    'target': form['url'],
                    'method': form['method'],
                    'field': input_field['name'],
                    'payload': {
                        'true': "1' AND '1'='1",
                        'false': "1' AND '1'='2"
                    },
                    'severity': 'CRITICAL'
                })
    
    def _generate_api_tests(self, api: Dict):
        """Genera pruebas para APIs"""
        endpoint = api.get('endpoint', '')
        method = api.get('method', 'GET')
        
        # IDOR Tests
        if any(param in endpoint.lower() for param in ['id=', 'user=', 'account=']):
            self.test_cases.append({
                'type': 'IDOR',
                'category': 'OWASP_A01_BROKEN_ACCESS_CONTROL',
                'target': endpoint,
                'method': method,
                'payload': 'id_manipulation',
                'severity': 'HIGH'
            })
        
        # Path Traversal
        for payload in PATH_TRAVERSAL_PAYLOADS:
            self.test_cases.append({
                'type': 'PATH_TRAVERSAL',
                'category': 'OWASP_A01_BROKEN_ACCESS_CONTROL',
                'target': endpoint,
                'method': method,
                'payload': payload,
                'severity': 'HIGH'
            })
        
        # Mass Assignment
        if method in ['POST', 'PUT', 'PATCH']:
            self.test_cases.append({
                'type': 'MASS_ASSIGNMENT',
                'category': 'OWASP_A04_INSECURE_DESIGN',
                'target': endpoint,
                'method': method,
                'payload': {'role': 'admin', 'isAdmin': True},
                'severity': 'MEDIUM'
            })
    
    def _generate_endpoint_tests(self, endpoint: str):
        """Genera pruebas generales para endpoints"""
        
        # Security Headers Test
        self.test_cases.append({
            'type': 'SECURITY_HEADERS',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # CORS Test
        self.test_cases.append({
            'type': 'CORS',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': endpoint,
            'method': 'OPTIONS',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # Clickjacking Test
        self.test_cases.append({
            'type': 'CLICKJACKING',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # HTTPS Enforcement
        if endpoint.startswith('http://'):
            self.test_cases.append({
                'type': 'HTTPS_ENFORCEMENT',
                'category': 'OWASP_A02_CRYPTOGRAPHIC_FAILURES',
                'target': endpoint,
                'method': 'GET',
                'payload': None,
                'severity': 'HIGH'
            })
    
    def generate_additional_tests(self, target_url: str) -> List[Dict]:
        """Genera pruebas adicionales específicas"""
        additional = []
        
        # Rate Limiting Test (A09)
        additional.append({
            'type': 'RATE_LIMITING',
            'category': 'OWASP_A09_LOGGING_FAILURES',
            'target': target_url,
            'method': 'GET',
            'payload': 'multiple_requests',
            'severity': 'LOW'
        })
        
        # User Enumeration (A07)
        additional.append({
            'type': 'USER_ENUMERATION',
            'category': 'OWASP_A07_AUTH_FAILURES',
            'target': target_url,
            'method': 'POST',
            'payload': {'username': 'test@test.com'},
            'severity': 'MEDIUM'
        })
        
        # Server Information Disclosure (A06)
        additional.append({
            'type': 'SERVER_INFO_DISCLOSURE',
            'category': 'OWASP_A06_VULNERABLE_COMPONENTS',
            'target': target_url,
            'method': 'GET',
            'payload': None,
            'severity': 'LOW'
        })
        
        # Authentication Bypass (A07)
        additional.append({
            'type': 'AUTH_BYPASS',
            'category': 'OWASP_A07_AUTH_FAILURES',
            'target': target_url,
            'method': 'GET',
            'payload': None,
            'severity': 'CRITICAL'
        })
        
        # Sensitive Data Exposure (A02)
        additional.append({
            'type': 'SENSITIVE_DATA_EXPOSURE',
            'category': 'OWASP_A02_CRYPTOGRAPHIC_FAILURES',
            'target': target_url,
            'method': 'GET',
            'payload': None,
            'severity': 'HIGH'
        })
        
        # Token Storage (A02)
        additional.append({
            'type': 'TOKEN_STORAGE',
            'category': 'OWASP_A02_CRYPTOGRAPHIC_FAILURES',
            'target': target_url,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # Secure Cookies (A02)
        additional.append({
            'type': 'SECURE_COOKIES',
            'category': 'OWASP_A02_CRYPTOGRAPHIC_FAILURES',
            'target': target_url,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # Directory Listing (A05)
        additional.append({
            'type': 'DIRECTORY_LISTING',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': target_url.rstrip('/') + '/',
            'method': 'GET',
            'payload': None,
            'severity': 'LOW'
        })
        
        # Backup Files (A05)
        for ext in ['.bak', '.old', '.backup', '.zip', '.tar.gz']:
            additional.append({
                'type': 'BACKUP_FILES',
                'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
                'target': target_url + ext,
                'method': 'GET',
                'payload': None,
                'severity': 'MEDIUM'
            })
        
        # Open Redirect (A01)
        additional.append({
            'type': 'OPEN_REDIRECT',
            'category': 'OWASP_A01_BROKEN_ACCESS_CONTROL',
            'target': target_url,
            'method': 'GET',
            'field': 'redirect',
            'payload': 'https://evil.com',
            'severity': 'MEDIUM'
        })
        
        # Host Header Injection (A05)
        additional.append({
            'type': 'HOST_HEADER_INJECTION',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': target_url,
            'method': 'GET',
            'payload': 'evil.com',
            'severity': 'MEDIUM'
        })
        
        # XXE (A03)
        additional.append({
            'type': 'XXE',
            'category': 'OWASP_A03_INJECTION',
            'target': target_url,
            'method': 'POST',
            'payload': '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>',
            'severity': 'HIGH'
        })
        
        # Path Traversal adicionales (A01)
        for payload in PATH_TRAVERSAL_PAYLOADS:
            additional.append({
                'type': 'PATH_TRAVERSAL',
                'category': 'OWASP_A01_BROKEN_ACCESS_CONTROL',
                'target': target_url,
                'method': 'GET',
                'field': 'file',
                'payload': payload,
                'severity': 'HIGH'
            })
        
        return additional
    
    def _generate_owasp_top10_tests(self, endpoint: str):
        """Genera pruebas completas OWASP Top 10 para un endpoint"""
        
        # A01 - Broken Access Control
        self.test_cases.append({
            'type': 'IDOR',
            'category': 'OWASP_A01_BROKEN_ACCESS_CONTROL',
            'target': endpoint,
            'method': 'GET',
            'payload': 'id_manipulation',
            'severity': 'HIGH'
        })
        
        # A02 - Cryptographic Failures
        self.test_cases.append({
            'type': 'HTTPS_ENFORCEMENT',
            'category': 'OWASP_A02_CRYPTOGRAPHIC_FAILURES',
            'target': endpoint.replace('https://', 'http://'),
            'method': 'GET',
            'payload': None,
            'severity': 'HIGH'
        })
        
        # A03 - Injection (XSS, SQLi)
        for payload in XSS_PAYLOADS[:3]:
            self.test_cases.append({
                'type': 'XSS',
                'category': 'OWASP_A03_INJECTION',
                'target': endpoint,
                'method': 'GET',
                'field': 'q',
                'payload': payload,
                'severity': 'HIGH'
            })
        
        for payload in SQL_INJECTION_PAYLOADS[:3]:
            self.test_cases.append({
                'type': 'SQL_INJECTION',
                'category': 'OWASP_A03_INJECTION',
                'target': endpoint,
                'method': 'GET',
                'field': 'id',
                'payload': payload,
                'severity': 'CRITICAL'
            })
        
        # A04 - Insecure Design
        self.test_cases.append({
            'type': 'MASS_ASSIGNMENT',
            'category': 'OWASP_A04_INSECURE_DESIGN',
            'target': endpoint,
            'method': 'POST',
            'payload': {'role': 'admin', 'isAdmin': True},
            'severity': 'MEDIUM'
        })
        
        # A05 - Security Misconfiguration
        self.test_cases.append({
            'type': 'SECURITY_HEADERS',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        self.test_cases.append({
            'type': 'CORS',
            'category': 'OWASP_A05_SECURITY_MISCONFIGURATION',
            'target': endpoint,
            'method': 'OPTIONS',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # A06 - Vulnerable Components
        self.test_cases.append({
            'type': 'COMPONENT_DETECTION',
            'category': 'OWASP_A06_VULNERABLE_COMPONENTS',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # A07 - Identification and Authentication Failures
        self.test_cases.append({
            'type': 'AUTH_BYPASS',
            'category': 'OWASP_A07_AUTH_FAILURES',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'CRITICAL'
        })
        
        # A08 - Software and Data Integrity Failures
        self.test_cases.append({
            'type': 'CSRF',
            'category': 'OWASP_A08_INTEGRITY_FAILURES',
            'target': endpoint,
            'method': 'GET',
            'payload': None,
            'severity': 'MEDIUM'
        })
        
        # A09 - Security Logging and Monitoring Failures
        self.test_cases.append({
            'type': 'RATE_LIMITING',
            'category': 'OWASP_A09_LOGGING_FAILURES',
            'target': endpoint,
            'method': 'GET',
            'payload': 'multiple_requests',
            'severity': 'LOW'
        })
        
        # A10 - Server-Side Request Forgery (SSRF)
        self.test_cases.append({
            'type': 'SSRF',
            'category': 'OWASP_A10_SSRF',
            'target': endpoint,
            'method': 'GET',
            'field': 'url',
            'payload': 'http://localhost:8080',
            'severity': 'HIGH'
        })
