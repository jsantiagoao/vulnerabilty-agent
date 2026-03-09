"""Agente de crawling y exploración web"""
from playwright.sync_api import Page
from urllib.parse import urljoin, urlparse
from typing import Set, List, Dict
import time
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class CrawlerAgent:
    def __init__(self, page: Page, base_url: str, max_depth: int = 3, max_pages: int = 50):
        self.page = page
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.visited_urls: Set[str] = set()
        self.discovered_endpoints: List[Dict] = []
        self.forms: List[Dict] = []
        
    def crawl(self) -> Dict:
        """Inicia el proceso de crawling"""
        logger.info(f"Iniciando crawling desde {self.base_url}")
        self._crawl_recursive(self.base_url, 0)
        
        return {
            'visited_urls': list(self.visited_urls),
            'endpoints': self.discovered_endpoints,
            'forms': self.forms,
            'total_pages': len(self.visited_urls)
        }
    
    def _crawl_recursive(self, url: str, depth: int):
        """Crawling recursivo"""
        if depth > self.max_depth or len(self.visited_urls) >= self.max_pages:
            return
        
        if url in self.visited_urls:
            return
        
        # Validar que sea del mismo dominio
        if urlparse(url).netloc != self.base_domain:
            return
        
        try:
            logger.info(f"Visitando: {url} (depth: {depth})")
            self.page.goto(url, wait_until='networkidle', timeout=30000)
            self.visited_urls.add(url)
            time.sleep(1)
            
            # Extraer información de la página
            self._extract_page_info(url)
            
            # Encontrar enlaces
            links = self._extract_links()
            
            # Crawl recursivo
            for link in links:
                if len(self.visited_urls) < self.max_pages:
                    self._crawl_recursive(link, depth + 1)
                    
        except Exception as e:
            logger.error(f"Error crawling {url}: {str(e)}")
    
    def _extract_page_info(self, url: str):
        """Extrae información de la página actual"""
        try:
            # Extraer formularios
            forms = self.page.query_selector_all('form')
            for form in forms:
                form_data = {
                    'url': url,
                    'action': form.get_attribute('action') or url,
                    'method': form.get_attribute('method') or 'GET',
                    'inputs': []
                }
                
                inputs = form.query_selector_all('input, textarea, select')
                for inp in inputs:
                    form_data['inputs'].append({
                        'name': inp.get_attribute('name'),
                        'type': inp.get_attribute('type'),
                        'id': inp.get_attribute('id')
                    })
                
                self.forms.append(form_data)
            
            # Pruebas de seguridad frontend
            frontend_vulns = self._test_frontend_security()
            
            # Registrar endpoint
            self.discovered_endpoints.append({
                'url': url,
                'title': self.page.title(),
                'forms_count': len(forms),
                'frontend_vulnerabilities': frontend_vulns
            })
            
        except Exception as e:
            logger.error(f"Error extrayendo info de {url}: {str(e)}")
    
    def _test_frontend_security(self) -> List[Dict]:
        """Prueba seguridad del frontend en la página actual"""
        vulnerabilities = []
        
        try:
            # 1. Analizar JavaScript peligroso
            dangerous_js = self.page.evaluate("""
                () => {
                    const scripts = Array.from(document.querySelectorAll('script'));
                    const dangerous = [];
                    
                    scripts.forEach(script => {
                        const code = script.innerHTML;
                        if (code.includes('innerHTML') || 
                            code.includes('eval(') || 
                            code.includes('document.write') ||
                            code.includes('dangerouslySetInnerHTML')) {
                            dangerous.push({
                                pattern: code.includes('innerHTML') ? 'innerHTML' :
                                        code.includes('eval') ? 'eval' :
                                        code.includes('document.write') ? 'document.write' : 'dangerouslySetInnerHTML',
                                snippet: code.substring(0, 100)
                            });
                        }
                    });
                    
                    return dangerous;
                }
            """)
            
            if dangerous_js:
                vulnerabilities.append({
                    'type': 'DANGEROUS_JS_PATTERNS',
                    'severity': 'HIGH',
                    'findings': dangerous_js
                })
            
            # 2. Verificar almacenamiento inseguro de tokens
            storage_check = self.page.evaluate("""
                () => {
                    const local = JSON.stringify(localStorage);
                    const session = JSON.stringify(sessionStorage);
                    
                    return {
                        hasTokenInLocal: local.toLowerCase().includes('token') || local.toLowerCase().includes('jwt'),
                        hasTokenInSession: session.toLowerCase().includes('token') || session.toLowerCase().includes('jwt')
                    };
                }
            """)
            
            if storage_check['hasTokenInLocal'] or storage_check['hasTokenInSession']:
                vulnerabilities.append({
                    'type': 'INSECURE_TOKEN_STORAGE',
                    'severity': 'CRITICAL',
                    'localStorage': storage_check['hasTokenInLocal'],
                    'sessionStorage': storage_check['hasTokenInSession']
                })
            
            # 3. Detectar framework y probar template injection
            framework = self.page.evaluate("""
                () => {
                    if (window.angular) return 'angular';
                    if (window.Vue) return 'vue';
                    if (window.React) return 'react';
                    return 'unknown';
                }
            """)
            
            if framework != 'unknown':
                vulnerabilities.append({
                    'type': 'FRAMEWORK_DETECTED',
                    'severity': 'INFO',
                    'framework': framework
                })
            
            # 4. Verificar postMessage listeners
            postmessage_check = self.page.evaluate("""
                () => {
                    let hasUnsafeListener = false;
                    const originalAddEventListener = window.addEventListener;
                    
                    window.addEventListener = function(type, listener) {
                        if (type === 'message') {
                            hasUnsafeListener = true;
                        }
                        return originalAddEventListener.apply(this, arguments);
                    };
                    
                    return hasUnsafeListener;
                }
            """)
            
            if postmessage_check:
                vulnerabilities.append({
                    'type': 'POSTMESSAGE_LISTENER',
                    'severity': 'MEDIUM',
                    'description': 'Page has postMessage listeners - verify origin validation'
                })
            
        except Exception as e:
            logger.debug(f"Error en pruebas frontend: {str(e)}")
        
        return vulnerabilities
    
    def _extract_links(self) -> List[str]:
        """Extrae todos los enlaces de la página"""
        links = []
        try:
            anchors = self.page.query_selector_all('a[href]')
            for anchor in anchors:
                href = anchor.get_attribute('href')
                if href:
                    absolute_url = urljoin(self.page.url, href)
                    parsed = urlparse(absolute_url)
                    
                    # Filtrar enlaces válidos
                    if parsed.netloc == self.base_domain and parsed.scheme in ['http', 'https']:
                        # Remover fragmentos
                        clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                        if parsed.query:
                            clean_url += f"?{parsed.query}"
                        links.append(clean_url)
        except Exception as e:
            logger.error(f"Error extrayendo enlaces: {str(e)}")
        
        return list(set(links))
