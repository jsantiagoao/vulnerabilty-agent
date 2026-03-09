"""Agente de pruebas de seguridad frontend"""
from playwright.sync_api import Page
from typing import List, Dict
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class FrontendSecurityTester:
    def __init__(self, page: Page):
        self.page = page
        
    def test_dom_xss(self, url: str) -> List[Dict]:
        """Prueba DOM-based XSS"""
        vulnerabilities = []
        
        try:
            # Configurar manejador para bloquear alerts
            self.page.on('dialog', lambda dialog: dialog.dismiss())
            
            # Payloads para DOM XSS
            dom_payloads = [
                '#<img src=x onerror=alert(1)>',
                '?search=<svg onload=alert(1)>',
                '#"><script>alert(document.domain)</script>'
            ]
            
            for payload in dom_payloads:
                try:
                    # Inyectar detector de XSS ANTES de navegar
                    self.page.add_init_script("""
                        window.xssDetected = false;
                        const originalAlert = window.alert;
                        window.alert = function() { 
                            window.xssDetected = true;
                            // No mostrar el alert
                        };
                        console.log = function() { window.xssDetected = true; };
                    """)
                    
                    test_url = url + payload
                    self.page.goto(test_url, timeout=10000, wait_until='domcontentloaded')
                    
                    # Verificar si se ejecutó
                    xss_executed = self.page.evaluate("() => window.xssDetected")
                    
                    if xss_executed:
                        vulnerabilities.append({
                            'type': 'DOM_XSS',
                            'severity': 'CRITICAL',
                            'url': test_url,
                            'payload': payload,
                            'description': 'DOM-based XSS detected - JavaScript executed from URL'
                        })
                        break  # Una vulnerabilidad es suficiente
                        
                except Exception as e:
                    logger.debug(f"Error probando DOM XSS: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error en test_dom_xss: {e}")
        
        return vulnerabilities
    
    def test_input_sanitization(self) -> List[Dict]:
        """Prueba sanitización de inputs"""
        vulnerabilities = []
        
        try:
            # Encontrar todos los inputs
            inputs = self.page.query_selector_all('input[type="text"], input[type="search"], textarea')
            
            xss_payloads = [
                '<script>alert(1)</script>',
                '<img src=x onerror=alert(1)>',
                '"><svg onload=alert(1)>'
            ]
            
            for i, inp in enumerate(inputs[:3]):  # Limitar a 3 inputs
                try:
                    if not inp.is_visible() or not inp.is_enabled():
                        continue
                    
                    input_name = inp.get_attribute('name') or inp.get_attribute('id') or f'input_{i}'
                    
                    for payload in xss_payloads:
                        # Llenar input con payload
                        inp.fill(payload)
                        
                        # Verificar si se refleja sin sanitizar
                        page_content = self.page.content()
                        
                        if payload in page_content:
                            vulnerabilities.append({
                                'type': 'XSS_INPUT_REFLECTION',
                                'severity': 'HIGH',
                                'input': input_name,
                                'payload': payload,
                                'description': f'Input "{input_name}" reflects XSS payload without sanitization'
                            })
                            break
                            
                except Exception as e:
                    logger.debug(f"Error probando input: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error en test_input_sanitization: {e}")
        
        return vulnerabilities
    
    def test_template_injection(self) -> List[Dict]:
        """Prueba inyección de templates"""
        vulnerabilities = []
        
        try:
            # Detectar framework
            framework = self.page.evaluate("""
                () => {
                    if (window.angular) return 'angular';
                    if (window.Vue) return 'vue';
                    if (window.React) return 'react';
                    return 'unknown';
                }
            """)
            
            if framework == 'unknown':
                return vulnerabilities
            
            # Payloads por framework
            payloads = {
                'angular': ['{{7*7}}', '{{constructor.constructor("alert(1)")()}}'],
                'vue': ['{{7*7}}', '{{_c.constructor("alert(1)")()}}'],
                'react': ['${7*7}', '${alert(1)}']
            }
            
            test_payloads = payloads.get(framework, [])
            
            # Probar en inputs
            inputs = self.page.query_selector_all('input[type="text"], textarea')
            
            for inp in inputs[:2]:  # Limitar a 2 inputs
                try:
                    if not inp.is_visible():
                        continue
                    
                    for payload in test_payloads:
                        inp.fill(payload)
                        self.page.wait_for_timeout(500)
                        
                        # Verificar si se evaluó (7*7 = 49)
                        content = self.page.content()
                        if '49' in content and payload == '{{7*7}}':
                            vulnerabilities.append({
                                'type': 'TEMPLATE_INJECTION',
                                'severity': 'CRITICAL',
                                'framework': framework,
                                'payload': payload,
                                'description': f'Template injection in {framework} - expression evaluated'
                            })
                            return vulnerabilities
                            
                except Exception as e:
                    logger.debug(f"Error probando template injection: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error en test_template_injection: {e}")
        
        return vulnerabilities
    
    def test_websocket_security(self) -> List[Dict]:
        """Prueba seguridad de WebSocket"""
        vulnerabilities = []
        
        try:
            # Detectar conexiones WebSocket
            ws_check = self.page.evaluate("""
                () => {
                    const wsConnections = [];
                    const OriginalWebSocket = window.WebSocket;
                    
                    window.WebSocket = function(url, protocols) {
                        wsConnections.push({
                            url: url,
                            secure: url.startsWith('wss://'),
                            protocols: protocols
                        });
                        return new OriginalWebSocket(url, protocols);
                    };
                    
                    // Esperar un momento para detectar conexiones
                    setTimeout(() => {}, 1000);
                    
                    return wsConnections;
                }
            """)
            
            for ws in ws_check:
                if not ws['secure']:
                    vulnerabilities.append({
                        'type': 'INSECURE_WEBSOCKET',
                        'severity': 'HIGH',
                        'url': ws['url'],
                        'description': 'WebSocket connection using ws:// instead of wss://'
                    })
                    
        except Exception as e:
            logger.debug(f"Error en test_websocket_security: {e}")
        
        return vulnerabilities
    
    def run_all_tests(self, url: str) -> List[Dict]:
        """Ejecuta todas las pruebas frontend"""
        all_vulnerabilities = []
        
        logger.info(f"  🔍 Ejecutando pruebas frontend en: {url}")
        
        # 1. DOM XSS
        dom_xss = self.test_dom_xss(url)
        all_vulnerabilities.extend(dom_xss)
        if dom_xss:
            logger.info(f"    ⚠️  DOM XSS detectado: {len(dom_xss)} vulnerabilidades")
        
        # 2. Input Sanitization
        input_vulns = self.test_input_sanitization()
        all_vulnerabilities.extend(input_vulns)
        if input_vulns:
            logger.info(f"    ⚠️  Inputs sin sanitizar: {len(input_vulns)} vulnerabilidades")
        
        # 3. Template Injection
        template_vulns = self.test_template_injection()
        all_vulnerabilities.extend(template_vulns)
        if template_vulns:
            logger.info(f"    ⚠️  Template injection: {len(template_vulns)} vulnerabilidades")
        
        # 4. WebSocket
        ws_vulns = self.test_websocket_security()
        all_vulnerabilities.extend(ws_vulns)
        if ws_vulns:
            logger.info(f"    ⚠️  WebSocket inseguro: {len(ws_vulns)} vulnerabilidades")
        
        if not all_vulnerabilities:
            logger.info(f"    ✅ No se encontraron vulnerabilidades frontend")
        
        return all_vulnerabilities
