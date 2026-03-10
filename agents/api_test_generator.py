"""Generador de pruebas especificas para APIs capturadas"""
import json
from pathlib import Path
from typing import List, Dict
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class APITestGenerator:
    """Genera pruebas de seguridad especificas para APIs reales capturadas"""
    
    def __init__(self, traffic_log_path: str = None):
        self.traffic_log = []
        self.api_endpoints = {}
        
        if traffic_log_path and Path(traffic_log_path).exists():
            self._load_traffic_log(traffic_log_path)
    
    def _load_traffic_log(self, traffic_log_path: str):
        """Carga el log de trafico capturado"""
        try:
            with open(traffic_log_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.traffic_log = data.get('api_calls', [])
            
            for call in self.traffic_log:
                key = f"{call['method']} {call['url']}"
                if key not in self.api_endpoints:
                    self.api_endpoints[key] = call
            
            logger.info(f"OK Trafico cargado: {len(self.traffic_log)} llamadas, {len(self.api_endpoints)} endpoints")
        except Exception as e:
            logger.warning(f"No se pudo cargar trafico: {str(e)}")
    
    def generate_api_tests(self) -> List[Dict]:
        """Genera pruebas especificas para cada API capturada"""
        tests = []
        
        for endpoint_key, api_call in self.api_endpoints.items():
            method = api_call.get('method', 'GET')
            url = api_call.get('url', '')
            post_data = api_call.get('post_data', {})
            headers = api_call.get('headers', {})
            
            if not url:
                continue
            
            logger.info(f"Generando pruebas para: {method} {url}")
            
            if method == 'POST':
                tests.extend(self._generate_post_api_tests(url, post_data, headers))
            elif method == 'GET':
                tests.extend(self._generate_get_api_tests(url, headers))
            elif method == 'PUT':
                tests.extend(self._generate_put_api_tests(url, post_data, headers))
            elif method == 'DELETE':
                tests.extend(self._generate_delete_api_tests(url, headers))
        
        logger.info(f"OK {len(tests)} pruebas generadas para APIs")
        return tests
    
    def _generate_post_api_tests(self, url: str, post_data: Dict, headers: Dict) -> List[Dict]:
        tests = []
        body_fields = self._extract_json_fields(post_data)
        
        for field in body_fields:
            tests.append({
                'type': 'SQL_INJECTION',
                'category': 'A03:2021 - Injection',
                'target': url,
                'method': 'POST',
                'field': field,
                'payload': "' OR '1'='1'; --",
                'severity': 'Critical',
                'original_value': body_fields.get(field),
                'description': f'SQL Injection en campo {field}',
                'layer': 'backend'
            })
        
        for field in body_fields:
            tests.append({
                'type': 'XSS',
                'category': 'A03:2021 - Injection',
                'target': url,
                'method': 'POST',
                'field': field,
                'payload': '<img src=x onerror="alert(\'XSS\')">',
                'severity': 'Critical',
                'original_value': body_fields.get(field),
                'description': f'XSS en campo {field}',
                'layer': 'backend'
            })
        
        for field in body_fields:
            if 'id' in field.lower():
                tests.append({
                    'type': 'IDOR',
                    'category': 'A01:2021 - Broken Access Control',
                    'target': url,
                    'method': 'POST',
                    'field': field,
                    'payload': '999999',
                    'severity': 'Critical',
                    'original_value': body_fields.get(field),
                    'description': f'IDOR - Cambiar {field} a valor diferente',
                    'layer': 'backend'
                })
        
        tests.append({
            'type': 'MASS_ASSIGNMENT',
            'category': 'A04:2021 - Insecure Design',
            'target': url,
            'method': 'POST',
            'payload': {'role': 'admin', 'isAdmin': True, 'permissions': ['*']},
            'severity': 'High',
            'description': 'Intentar asignar campos administrativos',
            'layer': 'backend'
        })
        
        tests.append({
            'type': 'AUTH_BYPASS',
            'category': 'A07:2021 - Identification & Authentication Failures',
            'target': url,
            'method': 'POST',
            'payload': None,
            'severity': 'Critical',
            'description': 'Verificar si API requiere autenticacion',
            'layer': 'backend'
        })
        
        return tests
    
    def _generate_get_api_tests(self, url: str, headers: Dict) -> List[Dict]:
        tests = []
        params = self._extract_url_params(url)
        
        for param in params:
            tests.append({
                'type': 'SQL_INJECTION',
                'category': 'A03:2021 - Injection',
                'target': url,
                'method': 'GET',
                'field': param,
                'payload': "' OR '1'='1",
                'severity': 'Critical',
                'original_value': params[param],
                'description': f'SQL Injection en parametro {param}',
                'layer': 'backend'
            })
        
        for param in params:
            tests.append({
                'type': 'XSS',
                'category': 'A03:2021 - Injection',
                'target': url,
                'method': 'GET',
                'field': param,
                'payload': '<script>alert("XSS")</script>',
                'severity': 'Critical',
                'original_value': params[param],
                'description': f'XSS en parametro {param}',
                'layer': 'backend'
            })
        
        for param in params:
            if 'id' in param.lower():
                tests.append({
                    'type': 'IDOR',
                    'category': 'A01:2021 - Broken Access Control',
                    'target': url,
                    'method': 'GET',
                    'field': param,
                    'payload': '999999',
                    'severity': 'Critical',
                    'original_value': params[param],
                    'description': f'IDOR - Cambiar {param} a valor diferente',
                    'layer': 'backend'
                })
        
        return tests
    
    def _generate_put_api_tests(self, url: str, post_data: Dict, headers: Dict) -> List[Dict]:
        tests = []
        body_fields = self._extract_json_fields(post_data)
        
        tests.append({
            'type': 'MASS_ASSIGNMENT',
            'category': 'A04:2021 - Insecure Design',
            'target': url,
            'method': 'PUT',
            'payload': {'role': 'admin', 'isAdmin': True},
            'severity': 'High',
            'description': 'Intentar modificar campos administrativos',
            'layer': 'backend'
        })
        
        for field in body_fields:
            if 'id' in field.lower():
                tests.append({
                    'type': 'IDOR',
                    'category': 'A01:2021 - Broken Access Control',
                    'target': url,
                    'method': 'PUT',
                    'field': field,
                    'payload': '999999',
                    'severity': 'Critical',
                    'original_value': body_fields.get(field),
                    'description': f'IDOR en PUT - Modificar recurso de otro usuario',
                    'layer': 'backend'
                })
        
        return tests
    
    def _generate_delete_api_tests(self, url: str, headers: Dict) -> List[Dict]:
        tests = []
        params = self._extract_url_params(url)
        
        for param in params:
            if 'id' in param.lower():
                tests.append({
                    'type': 'IDOR',
                    'category': 'A01:2021 - Broken Access Control',
                    'target': url,
                    'method': 'DELETE',
                    'field': param,
                    'payload': '999999',
                    'severity': 'Critical',
                    'original_value': params[param],
                    'description': f'IDOR en DELETE - Eliminar recurso de otro usuario',
                    'layer': 'backend'
                })
        
        tests.append({
            'type': 'AUTH_BYPASS',
            'category': 'A07:2021 - Identification & Authentication Failures',
            'target': url,
            'method': 'DELETE',
            'payload': None,
            'severity': 'Critical',
            'description': 'Verificar si DELETE requiere autenticacion',
            'layer': 'backend'
        })
        
        return tests
    
    def _extract_json_fields(self, data) -> Dict:
        fields = {}
        
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except:
                return fields
        
        if isinstance(data, dict):
            for key, value in data.items():
                fields[key] = value
        
        return fields
    
    def _extract_url_params(self, url: str) -> Dict:
        params = {}
        
        if '?' not in url:
            return params
        
        query_string = url.split('?')[1]
        for param in query_string.split('&'):
            if '=' in param:
                key, value = param.split('=', 1)
                params[key] = value
        
        return params
