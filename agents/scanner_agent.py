"""Agente de escaneo de seguridad - Ejecuta pruebas"""
import requests
import time
import random
from playwright.sync_api import Page
from typing import List, Dict
from tenacity import retry, stop_after_attempt, wait_exponential
from config.settings import SECURITY_HEADERS, SCANNER_CONFIG
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class SecurityScannerAgent:
    def __init__(self, page: Page, cookies: List[Dict]):
        self.page = page
        self.cookies = cookies
        self.session = self._create_session()
        self.results: List[Dict] = []
        self.adaptive_timeout = SCANNER_CONFIG.get('adaptive_timeout', True)
        self.current_timeout = SCANNER_CONFIG['timeout']
        
    def _create_session(self) -> requests.Session:
        """Crea sesión HTTP con cookies"""
        session = requests.Session()
        for cookie in self.cookies:
            session.cookies.set(cookie['name'], cookie['value'], domain=cookie.get('domain'))
        return session
    
    def execute_tests(self, test_cases: List[Dict]) -> List[Dict]:
        """Ejecuta todos los casos de prueba"""
        logger.info(f"Ejecutando {len(test_cases)} casos de prueba")
        
        for i, test in enumerate(test_cases):
            logger.info(f"Ejecutando prueba {i+1}/{len(test_cases)}: {test['type']}")
            
            try:
                result = self._execute_single_test(test)
                self.results.append(result)
                # Delay aleatorio para evitar detección
                delay = SCANNER_CONFIG['rate_limit_delay'] + random.uniform(0.5, 2.0)
                time.sleep(delay)
            except Exception as e:
                logger.error(f"Error en prueba {test['type']}: {str(e)}")
                self.results.append({
                    'test': test,
                    'status': 'ERROR',
                    'error': str(e),
                    'vulnerable': False
                })
        
        return self.results
    
    def _execute_single_test(self, test: Dict) -> Dict:
        """Ejecuta una prueba individual"""
        test_type = test['type']
        
        # Asegurar que el test tenga método y endpoint
        if 'method' not in test:
            test['method'] = 'GET'
        if 'target' not in test:
            test['target'] = test.get('endpoint', '')
        
        if test_type == 'XSS':
            return self._test_xss(test)
        elif test_type == 'SQL_INJECTION':
            return self._test_sql_injection(test)
        elif test_type == 'BLIND_SQL_INJECTION':
            return self._test_blind_sql_injection(test)
        elif test_type == 'IDOR':
            return self._test_idor(test)
        elif test_type == 'SECURITY_HEADERS':
            return self._test_security_headers(test)
        elif test_type == 'CORS':
            return self._test_cors(test)
        elif test_type == 'CLICKJACKING':
            return self._test_clickjacking(test)
        elif test_type == 'CSRF':
            return self._test_csrf(test)
        elif test_type == 'RATE_LIMITING':
            return self._test_rate_limiting(test)
        elif test_type == 'AUTH_BYPASS':
            return self._test_auth_bypass(test)
        elif test_type == 'BUSINESS_LOGIC':
            return self._test_business_logic(test)
        elif test_type == 'SSRF':
            return self._test_ssrf(test)
        elif test_type == 'COMPONENT_DETECTION':
            return self._test_component_detection(test)
        elif test_type == 'SENSITIVE_DATA_EXPOSURE':
            return self._test_sensitive_data(test)
        elif test_type == 'TOKEN_STORAGE':
            return self._test_token_storage(test)
        elif test_type == 'SECURE_COOKIES':
            return self._test_secure_cookies(test)
        elif test_type == 'DIRECTORY_LISTING':
            return self._test_directory_listing(test)
        elif test_type == 'BACKUP_FILES':
            return self._test_backup_files(test)
        elif test_type == 'OPEN_REDIRECT':
            return self._test_open_redirect(test)
        elif test_type == 'HOST_HEADER_INJECTION':
            return self._test_host_header_injection(test)
        elif test_type == 'XXE':
            return self._test_xxe(test)
        elif test_type == 'PATH_TRAVERSAL':
            return self._test_path_traversal(test)
        elif test_type == 'USER_ENUMERATION':
            return self._test_user_enumeration(test)
        elif test_type == 'SERVER_INFO_DISCLOSURE':
            return self._test_server_info(test)
        elif test_type == 'MASS_ASSIGNMENT':
            return self._test_mass_assignment(test)
        elif test_type == 'HTTPS_ENFORCEMENT':
            return self._test_https_enforcement(test)
        elif test_type == 'DOM_XSS':
            return self._test_dom_xss(test)
        elif test_type == 'TEMPLATE_INJECTION':
            return self._test_template_injection(test)
        else:
            return self._generic_test(test)
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _make_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """Hace request con reintentos automáticos"""
        timeout = kwargs.pop('timeout', self.current_timeout)
        response = self.session.request(method, url, timeout=timeout, **kwargs)
        
        # Ajustar timeout adaptativamente
        if self.adaptive_timeout:
            response_time = response.elapsed.total_seconds()
            if response_time > self.current_timeout * 0.8:
                self.current_timeout = min(
                    self.current_timeout + 5,
                    SCANNER_CONFIG.get('max_timeout', 60)
                )
        
        return response
    
    def _test_xss(self, test: Dict) -> Dict:
        """Prueba XSS con ejecución real de JavaScript"""
        try:
            # Prueba 1: Reflected XSS en respuesta
            response = self._make_request(
                'GET',
                test['target'],
                params={test['field']: test['payload']}
            )
            
            reflected = test['payload'] in response.text
            
            # Prueba 2: XSS ejecutable con Playwright
            xss_executed = False
            if reflected:
                try:
                    # Inyectar payload y verificar ejecución
                    test_url = f"{test['target']}?{test['field']}={test['payload']}"
                    self.page.goto(test_url, timeout=10000)
                    
                    # Detectar alert o cambios en DOM
                    self.page.wait_for_timeout(1000)
                    xss_executed = self.page.evaluate("() => window.xssExecuted === true")
                except:
                    pass
            
            vulnerable = reflected or xss_executed
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': response.status_code,
                'response_body': response.text[:500],
                'vulnerable': vulnerable,
                'xss_reflected': reflected,
                'xss_executed': xss_executed
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_sql_injection(self, test: Dict) -> Dict:
        """Prueba SQL Injection mejorada"""
        try:
            response = self._make_request(
                'GET',
                test['target'],
                params={test['field']: test['payload']}
            )
            
            sql_errors = [
                'sql syntax', 'mysql', 'postgresql', 'ora-', 'sqlite',
                'syntax error', 'unclosed quotation', 'quoted string',
                'microsoft sql', 'odbc', 'jdbc', 'warning: mysql'
            ]
            
            error_detected = any(error in response.text.lower() for error in sql_errors)
            
            # Detectar cambios en tiempo de respuesta (time-based)
            time_based = False
            if 'SLEEP' in test['payload'].upper() or 'WAITFOR' in test['payload'].upper():
                time_based = response.elapsed.total_seconds() > 5
            
            vulnerable = error_detected or time_based
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': response.status_code,
                'response_body': response.text[:500],
                'vulnerable': vulnerable,
                'error_based': error_detected,
                'time_based': time_based,
                'response_time': response.elapsed.total_seconds()
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_blind_sql_injection(self, test: Dict) -> Dict:
        """Prueba Blind SQL Injection basada en booleanos"""
        try:
            # Payload verdadero
            true_payload = test['payload'].get('true', "1' AND '1'='1")
            response_true = self._make_request(
                'GET',
                test['target'],
                params={test['field']: true_payload}
            )
            
            # Payload falso
            false_payload = test['payload'].get('false', "1' AND '1'='2")
            response_false = self._make_request(
                'GET',
                test['target'],
                params={test['field']: false_payload}
            )
            
            # Comparar respuestas
            len_diff = abs(len(response_true.text) - len(response_false.text))
            time_diff = abs(response_true.elapsed.total_seconds() - response_false.elapsed.total_seconds())
            
            # Vulnerable si hay diferencias significativas
            vulnerable = len_diff > 100 or time_diff > 1
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable,
                'length_difference': len_diff,
                'time_difference': time_diff
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_auth_bypass(self, test: Dict) -> Dict:
        """Prueba bypass de autenticación"""
        try:
            # Intentar acceso sin cookies
            session_no_auth = requests.Session()
            response = session_no_auth.get(test['target'], timeout=self.current_timeout)
            
            # Vulnerable si retorna 200 en lugar de 401/403
            vulnerable = response.status_code == 200 and len(response.text) > 500
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': response.status_code,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_business_logic(self, test: Dict) -> Dict:
        """Prueba fallas de lógica de negocio"""
        try:
            # Ejemplo: manipulación de cantidad/precio
            payload = test.get('payload', {})
            response = self._make_request(
                test['method'],
                test['target'],
                json=payload
            )
            
            # Detectar si acepta valores negativos o manipulados
            vulnerable = response.status_code in [200, 201] and 'error' not in response.text.lower()
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': response.status_code,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_ssrf(self, test: Dict) -> Dict:
        """Prueba SSRF (Server-Side Request Forgery)"""
        try:
            ssrf_payloads = [
                'http://localhost',
                'http://127.0.0.1',
                'http://169.254.169.254',  # AWS metadata
                'http://[::1]'
            ]
            
            for payload in ssrf_payloads:
                response = self._make_request(
                    'GET',
                    test['target'],
                    params={test.get('field', 'url'): payload}
                )
                
                # Detectar si el servidor hace la petición
                if response.status_code == 200 and len(response.text) > 100:
                    return {
                        'test': test,
                        'status': 'VULNERABLE',
                        'payload': payload,
                        'vulnerable': True
                    }
            
            return {
                'test': test,
                'status': 'SAFE',
                'vulnerable': False
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_component_detection(self, test: Dict) -> Dict:
        """Detecta componentes vulnerables"""
        try:
            response = self._make_request('GET', test['target'])
            
            vulnerable_headers = []
            headers_to_check = ['Server', 'X-Powered-By', 'X-AspNet-Version']
            
            for header in headers_to_check:
                if header in response.headers:
                    vulnerable_headers.append(f"{header}: {response.headers[header]}")
            
            vulnerable = len(vulnerable_headers) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'exposed_headers': vulnerable_headers,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_idor(self, test: Dict) -> Dict:
        """Prueba IDOR mejorada"""
        try:
            # Probar con diferentes IDs
            original_response = self._make_request('GET', test['target'])
            
            # Modificar ID en la URL
            modified_url = test['target'].replace('id=1', 'id=2').replace('id=999', 'id=1000')
            modified_response = self._make_request('GET', modified_url)
            
            vulnerable = (modified_response.status_code == 200 and 
                         len(modified_response.text) > 100)
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': modified_response.status_code,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_security_headers(self, test: Dict) -> Dict:
        """Prueba headers de seguridad"""
        try:
            response = self._make_request('GET', test['target'])
            
            missing_headers = []
            for header in SECURITY_HEADERS:
                if header not in response.headers:
                    missing_headers.append(header)
            
            vulnerable = len(missing_headers) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'missing_headers': missing_headers,
                'headers': dict(response.headers),
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_cors(self, test: Dict) -> Dict:
        """Prueba configuración CORS"""
        try:
            headers = {'Origin': 'https://evil.com'}
            response = self._make_request('OPTIONS', test['target'], headers=headers)
            
            acao = response.headers.get('Access-Control-Allow-Origin', '')
            vulnerable = acao == '*' or 'evil.com' in acao
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'cors_header': acao,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_clickjacking(self, test: Dict) -> Dict:
        """Prueba protección contra clickjacking"""
        try:
            response = self._make_request('GET', test['target'])
            
            x_frame = response.headers.get('X-Frame-Options', '')
            csp = response.headers.get('Content-Security-Policy', '')
            
            vulnerable = not x_frame and 'frame-ancestors' not in csp
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'x_frame_options': x_frame,
                'csp': csp,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_csrf(self, test: Dict) -> Dict:
        """Prueba protección CSRF"""
        try:
            response = self._make_request('GET', test['target'])
            
            has_csrf_token = 'csrf' in response.text.lower() or '_token' in response.text.lower()
            
            return {
                'test': test,
                'status': 'SAFE' if has_csrf_token else 'VULNERABLE',
                'has_csrf_token': has_csrf_token,
                'vulnerable': not has_csrf_token
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_rate_limiting(self, test: Dict) -> Dict:
        """Prueba rate limiting"""
        try:
            responses = []
            for i in range(50):
                r = self._make_request('GET', test['target'])
                responses.append(r.status_code)
                if r.status_code == 429:
                    break
            
            vulnerable = 429 not in responses
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'requests_sent': len(responses),
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _generic_test(self, test: Dict) -> Dict:
        """Prueba genérica"""
        try:
            response = self._make_request(
                test['method'],
                test['target']
            )
            
            return {
                'test': test,
                'status': 'COMPLETED',
                'response_code': response.status_code,
                'vulnerable': False
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_sensitive_data(self, test: Dict) -> Dict:
        """Detecta exposición de datos sensibles"""
        try:
            response = self._make_request('GET', test['target'])
            
            sensitive_patterns = [
                r'password', r'api[_-]?key', r'secret', r'token',
                r'\d{3}-\d{2}-\d{4}',  # SSN
                r'\d{16}',  # Credit card
            ]
            
            import re
            found_patterns = []
            for pattern in sensitive_patterns:
                if re.search(pattern, response.text, re.IGNORECASE):
                    found_patterns.append(pattern)
            
            vulnerable = len(found_patterns) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'found_patterns': found_patterns,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_token_storage(self, test: Dict) -> Dict:
        """Verifica almacenamiento inseguro de tokens"""
        try:
            self.page.goto(test['target'], timeout=10000)
            
            # Verificar localStorage y sessionStorage
            local_storage = self.page.evaluate("() => JSON.stringify(localStorage)")
            session_storage = self.page.evaluate("() => JSON.stringify(sessionStorage)")
            
            vulnerable = 'token' in local_storage.lower() or 'token' in session_storage.lower()
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_secure_cookies(self, test: Dict) -> Dict:
        """Verifica cookies seguras"""
        try:
            response = self._make_request('GET', test['target'])
            
            insecure_cookies = []
            for cookie in self.cookies:
                if not cookie.get('secure') or not cookie.get('httpOnly'):
                    insecure_cookies.append(cookie['name'])
            
            vulnerable = len(insecure_cookies) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'insecure_cookies': insecure_cookies,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_directory_listing(self, test: Dict) -> Dict:
        """Detecta directory listing"""
        try:
            response = self._make_request('GET', test['target'])
            
            listing_indicators = ['Index of', 'Directory listing', 'Parent Directory']
            vulnerable = any(indicator in response.text for indicator in listing_indicators)
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_backup_files(self, test: Dict) -> Dict:
        """Detecta archivos de backup"""
        try:
            response = self._make_request('GET', test['target'])
            vulnerable = response.status_code == 200 and len(response.text) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'SAFE', 'vulnerable': False}
    
    def _test_open_redirect(self, test: Dict) -> Dict:
        """Detecta open redirect"""
        try:
            response = self._make_request(
                'GET',
                test['target'],
                params={test.get('field', 'redirect'): test['payload']},
                allow_redirects=False
            )
            
            vulnerable = (response.status_code in [301, 302, 303, 307, 308] and
                         test['payload'] in response.headers.get('Location', ''))
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_host_header_injection(self, test: Dict) -> Dict:
        """Detecta host header injection"""
        try:
            response = self._make_request(
                'GET',
                test['target'],
                headers={'Host': test['payload']}
            )
            
            vulnerable = test['payload'] in response.text
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_xxe(self, test: Dict) -> Dict:
        """Detecta XXE"""
        try:
            response = self._make_request(
                'POST',
                test['target'],
                data=test['payload'],
                headers={'Content-Type': 'application/xml'}
            )
            
            xxe_indicators = ['root:', '/etc/passwd', 'ENTITY']
            vulnerable = any(indicator in response.text for indicator in xxe_indicators)
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_path_traversal(self, test: Dict) -> Dict:
        """Detecta path traversal"""
        try:
            response = self._make_request(
                'GET',
                test['target'],
                params={test.get('field', 'file'): test['payload']}
            )
            
            traversal_indicators = ['root:', '[boot loader]', 'bin/bash']
            vulnerable = any(indicator in response.text for indicator in traversal_indicators)
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_user_enumeration(self, test: Dict) -> Dict:
        """Detecta enumeración de usuarios"""
        try:
            response1 = self._make_request(
                'POST',
                test['target'],
                json={'username': 'existinguser@test.com', 'password': 'wrong'}
            )
            
            response2 = self._make_request(
                'POST',
                test['target'],
                json={'username': 'nonexistent@test.com', 'password': 'wrong'}
            )
            
            vulnerable = response1.text != response2.text or response1.status_code != response2.status_code
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_server_info(self, test: Dict) -> Dict:
        """Detecta información del servidor"""
        try:
            response = self._make_request('GET', test['target'])
            
            info_headers = []
            for header in ['Server', 'X-Powered-By', 'X-AspNet-Version', 'X-AspNetMvc-Version']:
                if header in response.headers:
                    info_headers.append(f"{header}: {response.headers[header]}")
            
            vulnerable = len(info_headers) > 0
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'info_headers': info_headers,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_mass_assignment(self, test: Dict) -> Dict:
        """Detecta mass assignment"""
        try:
            response = self._make_request(
                test['method'],
                test['target'],
                json=test['payload']
            )
            
            vulnerable = response.status_code in [200, 201] and 'error' not in response.text.lower()
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_https_enforcement(self, test: Dict) -> Dict:
        """Verifica HTTPS enforcement"""
        try:
            if test['target'].startswith('http://'):
                response = self._make_request('GET', test['target'], allow_redirects=False)
                
                # Vulnerable si no redirige a HTTPS
                vulnerable = response.status_code not in [301, 302, 307, 308]
                
                return {
                    'test': test,
                    'status': 'VULNERABLE' if vulnerable else 'SAFE',
                    'vulnerable': vulnerable
                }
            else:
                return {'test': test, 'status': 'SAFE', 'vulnerable': False}
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_dom_xss(self, test: Dict) -> Dict:
        """Prueba DOM-based XSS"""
        try:
            # Inyectar detector de XSS
            self.page.add_init_script("""
                window.xssDetected = false;
                const originalAlert = window.alert;
                window.alert = function() { 
                    window.xssDetected = true;
                };
            """)
            
            test_url = f"{test['target']}{test.get('payload', '#<img src=x onerror=alert(1)>')}"
            self.page.goto(test_url, timeout=10000, wait_until='domcontentloaded')
            self.page.wait_for_timeout(1000)
            
            xss_executed = self.page.evaluate("() => window.xssDetected")
            
            return {
                'test': test,
                'status': 'VULNERABLE' if xss_executed else 'SAFE',
                'vulnerable': xss_executed
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
    
    def _test_template_injection(self, test: Dict) -> Dict:
        """Prueba Template Injection"""
        try:
            response = self._make_request(
                'GET',
                test['target'],
                params={test.get('field', 'q'): test.get('payload', '{{7*7}}')}
            )
            
            # Verificar si se evaluó la expresión (7*7 = 49)
            vulnerable = '49' in response.text and '{{' not in response.text
            
            return {
                'test': test,
                'status': 'VULNERABLE' if vulnerable else 'SAFE',
                'response_code': response.status_code,
                'vulnerable': vulnerable
            }
        except Exception as e:
            return {'test': test, 'status': 'ERROR', 'error': str(e), 'vulnerable': False}
