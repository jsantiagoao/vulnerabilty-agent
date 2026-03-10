"""Interceptor de tráfico HTTP - Versión simplificada"""
from playwright.sync_api import Page, Route
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class TrafficInterceptor:
    def __init__(self, page: Page, evidence_folder: str):
        self.page = page
        self.evidence_folder = Path(evidence_folder)
        self.traffic_log = []
        self.counter = 0
        self.page_snapshots = []
        
    def start_interception(self):
        """Inicia interceptación de tráfico HTTP"""
        logger.info("🔍 Iniciando interceptación de tráfico HTTP...")
        
        # Interceptar solo requests, no responses
        self.page.on('request', self._capture_request)
        self.page.on('response', self._capture_response)
        
        logger.info("✅ Interceptación activa")
    
    def _capture_request(self, request):
        """Captura información del request"""
        try:
            self.traffic_log.append({
                'id': self.counter,
                'timestamp': datetime.now().isoformat(),
                'method': request.method,
                'url': request.url,
                'headers': dict(request.headers),
                'post_data': request.post_data,
                'resource_type': request.resource_type
            })
            self.counter += 1
        except:
            pass
    
    def _capture_response(self, response):
        """Captura información del response"""
        try:
            if '/api/' in response.url:
                logger.debug(f"  📡 {response.request.method} {response.url} -> {response.status}")
        except:
            pass
    
    def capture_page_snapshot(self, url: str):
        """Captura snapshot completo de la página"""
        try:
            snapshot = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'title': self.page.title(),
                'html': self.page.content(),
                'forms': self._extract_forms(),
                'scripts': self._extract_scripts(),
                'storage': self._extract_storage()
            }
            
            self.page_snapshots.append(snapshot)
            logger.info(f"📸 Snapshot capturado: {url}")
            return snapshot
            
        except Exception as e:
            logger.error(f"Error capturando snapshot: {str(e)}")
            return None
    
    def _extract_forms(self) -> List[Dict]:
        """Extrae formularios"""
        try:
            return self.page.evaluate("""
                () => {
                    const forms = [];
                    document.querySelectorAll('form').forEach((form, idx) => {
                        const formData = {
                            id: form.id || `form_${idx}`,
                            name: form.name,
                            action: form.action,
                            method: form.method || 'GET',
                            inputs: []
                        };
                        
                        form.querySelectorAll('input').forEach(inp => {
                            formData.inputs.push({
                                name: inp.name,
                                type: inp.type,
                                required: inp.required
                            });
                        });
                        
                        forms.push(formData);
                    });
                    return forms;
                }
            """)
        except:
            return []
    
    def _extract_scripts(self) -> Dict:
        """Extrae scripts"""
        try:
            return self.page.evaluate("""
                () => {
                    const scripts = {
                        external: [],
                        bundles: []
                    };
                    
                    document.querySelectorAll('script[src]').forEach(script => {
                        scripts.external.push({src: script.src});
                        if (script.src.includes('bundle') || script.src.includes('app.js')) {
                            scripts.bundles.push(script.src);
                        }
                    });
                    
                    return scripts;
                }
            """)
        except:
            return {'external': [], 'bundles': []}
    
    def _extract_storage(self) -> Dict:
        """Extrae storage"""
        try:
            return self.page.evaluate("""
                () => {
                    const storage = {localStorage: {}, sessionStorage: {}};
                    for (let i = 0; i < localStorage.length; i++) {
                        const key = localStorage.key(i);
                        storage.localStorage[key] = localStorage.getItem(key);
                    }
                    for (let i = 0; i < sessionStorage.length; i++) {
                        const key = sessionStorage.key(i);
                        storage.sessionStorage[key] = sessionStorage.getItem(key);
                    }
                    return storage;
                }
            """)
        except:
            return {'localStorage': {}, 'sessionStorage': {}}
    
    def save_traffic_log(self, output_path: str = None):
        """Guarda log de tráfico"""
        if not output_path:
            output_path = self.evidence_folder / 'traffic_log.json'
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        traffic_summary = {
            'total_requests': len(self.traffic_log),
            'timestamp': datetime.now().isoformat(),
            'api_calls': [t for t in self.traffic_log if '/api/' in t['url']],
            'requests': self.traffic_log
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(traffic_summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Log de tráfico guardado: {output_path}")
        logger.info(f"   - Total requests: {len(self.traffic_log)}")
        logger.info(f"   - API calls: {len(traffic_summary['api_calls'])}")
        
        return output_path
    
    def save_page_snapshots(self, output_path: str = None):
        """Guarda snapshots"""
        if not output_path:
            output_path = self.evidence_folder / 'page_snapshots.json'
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        snapshots_summary = []
        for i, snap in enumerate(self.page_snapshots):
            summary = {
                'url': snap['url'],
                'timestamp': snap['timestamp'],
                'title': snap['title'],
                'html_size': len(snap['html']),
                'forms_count': len(snap['forms']),
                'scripts': snap['scripts'],
                'storage': snap['storage'],
                'forms': snap['forms']
            }
            snapshots_summary.append(summary)
            
            # Guardar HTML
            html_path = self.evidence_folder / f'page_{i:03d}.html'
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(snap['html'])
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(snapshots_summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Snapshots guardados: {output_path}")
        logger.info(f"   - Total páginas: {len(self.page_snapshots)}")
        
        return output_path
    
    def generate_inventory_report(self, output_path: str = None):
        """Genera inventario"""
        if not output_path:
            output_path = self.evidence_folder / 'communication_inventory.json'
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        endpoints = {}
        for entry in self.traffic_log:
            url = entry['url']
            method = entry['method']
            key = f"{method} {url}"
            
            if key not in endpoints:
                endpoints[key] = {
                    'method': method,
                    'url': url,
                    'headers': entry['headers'],
                    'calls': 0
                }
            endpoints[key]['calls'] += 1
        
        inventory = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_requests': len(self.traffic_log),
                'unique_endpoints': len(endpoints),
                'total_pages_captured': len(self.page_snapshots),
                'api_calls': len([e for e in self.traffic_log if '/api/' in e['url']])
            },
            'endpoints': endpoints,
            'forms_captured': sum(len(snap['forms']) for snap in self.page_snapshots),
            'scripts_found': sum(len(snap['scripts']['external']) for snap in self.page_snapshots)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(inventory, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📋 Inventario generado: {output_path}")
        logger.info(f"   - Endpoints únicos: {len(endpoints)}")
        logger.info(f"   - Formularios: {inventory['forms_captured']}")
        logger.info(f"   - Scripts: {inventory['scripts_found']}")
        
        return output_path
