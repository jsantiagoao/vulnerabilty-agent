"""Configuración global del sistema de pentesting"""
import os

# Configuración de navegador
BROWSER_CONFIG = {
    'headless': os.getenv('BROWSER_HEADLESS', 'false').lower() == 'true',
    'timeout': 30000,
    'viewport': {'width': 1920, 'height': 1080}
}

# Configuración de SSO Microsoft
SSO_CONFIG = {
    'email': os.getenv('SSO_EMAIL', ''),
    'password': os.getenv('SSO_PASSWORD', ''),
    'timeout': 60000
}

# Configuración de crawling
CRAWLER_CONFIG = {
    'max_depth': int(os.getenv('MAX_DEPTH', 3)),
    'max_pages': int(os.getenv('MAX_PAGES', 50)),
    'delay_between_requests': 1000,
    'follow_external_links': False
}

# Configuración de escaneo
SCANNER_CONFIG = {
    'rate_limit_delay': int(os.getenv('RATE_LIMIT_DELAY', 2)),
    'max_retries': int(os.getenv('MAX_RETRIES', 3)),
    'timeout': 30,
    'adaptive_timeout': True,
    'min_timeout': 10,
    'max_timeout': 60
}

# OWASP Top 10 + Pruebas adicionales
SECURITY_TESTS = {
    'owasp_top_10': [
        'broken_access_control',
        'cryptographic_failures',
        'injection',
        'insecure_design',
        'security_misconfiguration',
        'vulnerable_components',
        'identification_authentication_failures',
        'software_data_integrity_failures',
        'security_logging_monitoring_failures',
        'ssrf'
    ],
    'additional_tests': [
        'sensitive_data_exposure',
        'token_storage',
        'security_headers',
        'cors_misconfiguration',
        'rate_limiting',
        'user_enumeration',
        'clickjacking',
        'csrf',
        'secure_cookies',
        'https_enforcement',
        'server_information_disclosure',
        'directory_listing',
        'backup_files',
        'api_versioning',
        'mass_assignment',
        'xxe',
        'open_redirect',
        'host_header_injection'
    ]
}

# Payloads de prueba
XSS_PAYLOADS = [
    '<script>alert("XSS")</script>',
    '<img src=x onerror=alert("XSS")>',
    '"><script>alert(String.fromCharCode(88,83,83))</script>',
    '<svg/onload=alert("XSS")>',
    'javascript:alert("XSS")',
    '<iframe src="javascript:alert(\'XSS\')">',
    '<body onload=alert("XSS")>',
    '<input onfocus=alert("XSS") autofocus>',
    '<select onfocus=alert("XSS") autofocus>',
    '<textarea onfocus=alert("XSS") autofocus>'
]

SQL_INJECTION_PAYLOADS = [
    "' OR '1'='1",
    "1' OR '1'='1' --",
    "' UNION SELECT NULL--",
    "admin'--",
    "1' AND 1=1--",
    "' OR 1=1--",
    "1' UNION SELECT NULL,NULL,NULL--",
    "' AND '1'='1",
    "1' WAITFOR DELAY '0:0:5'--",
    "1' AND SLEEP(5)--"
]

PATH_TRAVERSAL_PAYLOADS = [
    '../../../etc/passwd',
    '..\\..\\..\\windows\\system.ini',
    '....//....//....//etc/passwd',
    '..%2F..%2F..%2Fetc%2Fpasswd',
    '..%5c..%5c..%5cwindows%5csystem.ini'
]

# Headers de seguridad esperados
SECURITY_HEADERS = [
    'X-Frame-Options',
    'X-Content-Type-Options',
    'Strict-Transport-Security',
    'Content-Security-Policy',
    'X-XSS-Protection',
    'Referrer-Policy',
    'Permissions-Policy'
]

# Severidad de vulnerabilidades
SEVERITY_LEVELS = {
    'CRITICAL': {'score': 10, 'color': '#d32f2f'},
    'HIGH': {'score': 8, 'color': '#f57c00'},
    'MEDIUM': {'score': 5, 'color': '#fbc02d'},
    'LOW': {'score': 3, 'color': '#388e3c'},
    'INFO': {'score': 1, 'color': '#1976d2'}
}

# Configuración de reporte
REPORT_CONFIG = {
    'company_name': '2bcore',
    'report_title': 'Auditoría de Seguridad Automatizada',
    'logo_path': 'assets/logo.png'
}
