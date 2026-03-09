"""Agente de recolección de evidencias"""
from playwright.sync_api import Page
from pathlib import Path
from typing import Dict, List
import json
from datetime import datetime
from utils.helpers import setup_logger, sanitize_filename

logger = setup_logger(__name__)

class EvidenceCollector:
    def __init__(self, evidence_folder: str, page: Page):
        self.evidence_folder = Path(evidence_folder)
        self.page = page
        self.evidence_counter = 0
        
    def collect_evidence(self, test_result: Dict, test_case: Dict) -> Dict:
        """Recolecta evidencia para un resultado de prueba"""
        self.evidence_counter += 1
        
        evidence = {
            'id': self.evidence_counter,
            'timestamp': datetime.now().isoformat(),
            'test_type': test_case['type'],
            'target': test_case['target'],
            'screenshot': None,
            'request': None,
            'response': None
        }
        
        try:
            # Capturar screenshot
            if test_result.get('vulnerable'):
                screenshot_path = self._capture_screenshot(test_case)
                evidence['screenshot'] = screenshot_path
            
            # Guardar request
            request_path = self._save_request(test_case)
            evidence['request'] = request_path
            
            # Guardar response
            response_path = self._save_response(test_result)
            evidence['response'] = response_path
            
            logger.info(f"Evidencia recolectada para {test_case['type']}")
            
        except Exception as e:
            logger.error(f"Error recolectando evidencia: {str(e)}")
        
        return evidence
    
    def _capture_screenshot(self, test_case: Dict) -> str:
        """Captura screenshot de la página"""
        try:
            filename = f"{self.evidence_counter:03d}_{sanitize_filename(test_case['type'])}.png"
            screenshot_path = self.evidence_folder / 'screenshots' / filename
            
            self.page.screenshot(path=str(screenshot_path), full_page=True)
            logger.info(f"Screenshot guardado: {filename}")
            
            return str(screenshot_path)
        except Exception as e:
            logger.error(f"Error capturando screenshot: {str(e)}")
            return None
    
    def _save_request(self, test_case: Dict) -> str:
        """Guarda información del request"""
        try:
            filename = f"{self.evidence_counter:03d}_request.json"
            request_path = self.evidence_folder / 'requests' / filename
            
            request_data = {
                'method': test_case.get('method'),
                'target': test_case.get('target'),
                'payload': test_case.get('payload'),
                'field': test_case.get('field')
            }
            
            with open(request_path, 'w', encoding='utf-8') as f:
                json.dump(request_data, f, indent=2, ensure_ascii=False)
            
            return str(request_path)
        except Exception as e:
            logger.error(f"Error guardando request: {str(e)}")
            return None
    
    def _save_response(self, test_result: Dict) -> str:
        """Guarda información del response"""
        try:
            filename = f"{self.evidence_counter:03d}_response.json"
            response_path = self.evidence_folder / 'responses' / filename
            
            response_data = {
                'status': test_result.get('status'),
                'response_code': test_result.get('response_code'),
                'vulnerable': test_result.get('vulnerable'),
                'response_body': test_result.get('response_body', '')[:1000]
            }
            
            with open(response_path, 'w', encoding='utf-8') as f:
                json.dump(response_data, f, indent=2, ensure_ascii=False)
            
            return str(response_path)
        except Exception as e:
            logger.error(f"Error guardando response: {str(e)}")
            return None
    
    def save_summary(self, all_results: List[Dict]):
        """Guarda resumen de todas las evidencias"""
        summary_path = self.evidence_folder / 'evidence_summary.json'
        
        summary = {
            'total_tests': len(all_results),
            'timestamp': datetime.now().isoformat(),
            'results': all_results
        }
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Resumen de evidencias guardado en {summary_path}")
