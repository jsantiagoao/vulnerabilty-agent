"""Agente de grabación de flujos de usuario"""
from playwright.sync_api import Page
import json
from datetime import datetime
from pathlib import Path
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class FlowRecorder:
    def __init__(self, page: Page):
        self.page = page
        self.api_calls = []
        self.actions = []
        self.visited_pages = set()  # URLs de páginas visitadas
        
    def start_recording(self):
        """Inicia grabación de APIs y acciones"""
        logger.info("🎬 Iniciando grabación de flujos...")
        
        # Limpiar datos previos
        self.api_calls = []
        self.actions = []
        self.visited_pages = set()
        
        # Interceptar requests de API
        self.page.on('request', self._capture_request)
        self.page.on('response', self._capture_response)
        
        # Capturar navegación
        self.page.on('framenavigated', self._capture_navigation)
        
        # Inyectar listener de clicks
        self.page.evaluate("""
            window.recordedActions = [];
            document.addEventListener('click', (e) => {
                const action = {
                    type: 'click',
                    selector: e.target.tagName.toLowerCase() + 
                             (e.target.id ? '#' + e.target.id : '') +
                             (e.target.className ? '.' + e.target.className.split(' ')[0] : ''),
                    text: e.target.innerText?.substring(0, 50),
                    timestamp: Date.now()
                };
                window.recordedActions.push(action);
            }, true);
        """)
        
        logger.info("✅ Grabación activa. Navega por la aplicación...")
    
    def _capture_request(self, request):
        """Captura requests de API"""
        if '/api/' in request.url or request.url.startswith('https://pre-intranet.2bcore.com.mx/api'):
            self.api_calls.append({
                'method': request.method,
                'url': request.url,
                'timestamp': datetime.now().isoformat()
            })
    
    def _capture_response(self, response):
        """Captura responses (opcional)"""
        pass
    
    def _capture_navigation(self, frame):
        """Captura navegación de páginas"""
        try:
            url = frame.url
            # Solo capturar URLs de páginas (no APIs)
            if '/api/' not in url and url.startswith('http'):
                self.visited_pages.add(url)
                logger.info(f"  📍 Página visitada: {url}")
        except:
            pass
    
    def stop_recording(self):
        """Detiene grabación y extrae acciones"""
        try:
            recorded = self.page.evaluate("() => window.recordedActions || []")
            self.actions = recorded
            logger.info(f"✅ Grabación detenida. {len(self.actions)} acciones capturadas")
        except:
            logger.warning("No se pudieron extraer acciones del navegador")
    
    def save_recording(self, output_path='config/recorded_flows.json'):
        """Guarda flujos grabados"""
        self.stop_recording()
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Eliminar APIs duplicadas
        unique_apis = {}
        for api in self.api_calls:
            key = f"{api['method']} {api['url']}"
            if key not in unique_apis:
                unique_apis[key] = api
        
        unique_api_list = list(unique_apis.values())
        
        data = {
            'timestamp': datetime.now().isoformat(),
            'actions': self.actions,
            'api_calls': unique_api_list,
            'visited_pages': list(self.visited_pages),
            'total_actions': len(self.actions),
            'total_apis': len(unique_api_list),
            'total_pages': len(self.visited_pages)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Flujos guardados en: {output_path}")
        logger.info(f"   - Acciones: {len(self.actions)}")
        logger.info(f"   - APIs: {len(self.api_calls)} capturadas, {len(unique_api_list)} únicas")
        logger.info(f"   - Páginas: {len(self.visited_pages)}")
        
        return output_path
