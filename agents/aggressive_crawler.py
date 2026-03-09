"""Crawler agresivo que interactúa con todos los elementos"""
from playwright.sync_api import Page
import time
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class AggressiveCrawler:
    def __init__(self, page: Page):
        self.page = page
        self.discovered_apis = []
        self.clicked_elements = []
        
    def crawl_aggressive(self, max_interactions=30):
        """Crawler que hace clic en TODO"""
        logger.info("🔍 Iniciando crawler agresivo...")
        
        # Interceptar APIs
        self.page.on('request', self._capture_api)
        
        # 1. Click en botones
        self._click_all_buttons(max_interactions)
        
        # 2. Abrir dropdowns/modals
        self._trigger_interactive_elements()
        
        # 3. Llenar formularios
        self._fill_forms()
        
        logger.info(f"✅ Crawler completado: {len(self.clicked_elements)} elementos, {len(self.discovered_apis)} APIs")
        
        return {
            'clicked_elements': self.clicked_elements,
            'apis': self.discovered_apis
        }
    
    def _click_all_buttons(self, max_clicks):
        """Click en todos los botones visibles"""
        try:
            buttons = self.page.query_selector_all('button, [role="button"], a.btn, input[type="submit"]')
            logger.info(f"   Encontrados {len(buttons)} botones")
            
            for i, btn in enumerate(buttons[:max_clicks]):
                try:
                    if btn.is_visible() and btn.is_enabled():
                        text = btn.inner_text()[:30] if btn.inner_text() else 'Sin texto'
                        logger.info(f"   Click {i+1}: {text}")
                        
                        btn.click(timeout=2000)
                        self.clicked_elements.append({'type': 'button', 'text': text})
                        time.sleep(1)
                        
                        # Esperar respuestas
                        self.page.wait_for_load_state('networkidle', timeout=3000)
                except Exception as e:
                    logger.debug(f"   Error en click: {e}")
                    continue
        except Exception as e:
            logger.warning(f"Error en _click_all_buttons: {e}")
    
    def _trigger_interactive_elements(self):
        """Abrir dropdowns, modals, tabs"""
        try:
            triggers = self.page.query_selector_all('[data-toggle], [aria-haspopup], [role="tab"]')
            logger.info(f"   Encontrados {len(triggers)} elementos interactivos")
            
            for trigger in triggers[:10]:
                try:
                    if trigger.is_visible():
                        trigger.click(timeout=2000)
                        time.sleep(0.5)
                except:
                    continue
        except Exception as e:
            logger.warning(f"Error en _trigger_interactive_elements: {e}")
    
    def _fill_forms(self):
        """Llenar formularios con datos de prueba"""
        try:
            inputs = self.page.query_selector_all('input[type="text"], input[type="email"], textarea')
            logger.info(f"   Encontrados {len(inputs)} campos de entrada")
            
            for inp in inputs[:10]:
                try:
                    if inp.is_visible() and inp.is_enabled():
                        inp_type = inp.get_attribute('type') or 'text'
                        
                        if inp_type == 'email':
                            inp.fill('test@test.com')
                        else:
                            inp.fill('test_data')
                        
                        time.sleep(0.3)
                except:
                    continue
        except Exception as e:
            logger.warning(f"Error en _fill_forms: {e}")
    
    def _capture_api(self, request):
        """Captura llamadas API"""
        if '/api/' in request.url:
            self.discovered_apis.append({
                'method': request.method,
                'url': request.url
            })
