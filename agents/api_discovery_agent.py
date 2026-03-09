"""Agente de descubrimiento de APIs"""
from playwright.sync_api import Page, Route
from typing import List, Dict
import json
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class APIDiscoveryAgent:
    def __init__(self, page: Page):
        self.page = page
        self.api_calls: List[Dict] = []
        self.endpoints: set = set()
        
    def start_interception(self):
        """Inicia la interceptación de tráfico de red"""
        logger.info("Iniciando interceptación de APIs")
        
        def handle_route(route: Route):
            request = route.request
            
            # Capturar información del request
            api_call = {
                'url': request.url,
                'method': request.method,
                'headers': request.headers,
                'post_data': request.post_data,
                'resource_type': request.resource_type
            }
            
            # Continuar con el request
            route.continue_()
            
            # Guardar si es una llamada API
            if self._is_api_call(request.url, request.resource_type):
                self.api_calls.append(api_call)
                self.endpoints.add(f"{request.method} {request.url}")
                logger.info(f"API detectada: {request.method} {request.url}")
        
        # Interceptar todas las requests
        self.page.route("**/*", handle_route)
    
    def _is_api_call(self, url: str, resource_type: str) -> bool:
        """Determina si una request es una llamada API"""
        api_indicators = ['/api/', '/rest/', '/graphql', '/v1/', '/v2/', '.json']
        
        if resource_type in ['xhr', 'fetch']:
            return True
        
        return any(indicator in url.lower() for indicator in api_indicators)
    
    def get_discovered_apis(self) -> Dict:
        """Retorna las APIs descubiertas"""
        return {
            'total_calls': len(self.api_calls),
            'unique_endpoints': list(self.endpoints),
            'api_calls': self.api_calls
        }
    
    def analyze_api_structure(self) -> List[Dict]:
        """Analiza la estructura de las APIs descubiertas"""
        analyzed_apis = []
        
        for call in self.api_calls:
            analysis = {
                'endpoint': call['url'],
                'method': call['method'],
                'has_authentication': 'authorization' in str(call['headers']).lower(),
                'content_type': call['headers'].get('content-type', ''),
                'parameters': self._extract_parameters(call)
            }
            analyzed_apis.append(analysis)
        
        return analyzed_apis
    
    def _extract_parameters(self, api_call: Dict) -> Dict:
        """Extrae parámetros de la llamada API"""
        params = {
            'query_params': [],
            'body_params': []
        }
        
        # Extraer query params de la URL
        if '?' in api_call['url']:
            query_string = api_call['url'].split('?')[1]
            params['query_params'] = query_string.split('&')
        
        # Extraer body params
        if api_call['post_data']:
            try:
                body = json.loads(api_call['post_data'])
                params['body_params'] = list(body.keys()) if isinstance(body, dict) else []
            except:
                pass
        
        return params
