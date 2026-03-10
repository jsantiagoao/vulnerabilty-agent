"""Generador de reportes HTML y PDF con separación Frontend/Backend"""
from jinja2 import Template
from datetime import datetime
from typing import Dict, List
from pathlib import Path
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class ReportGenerator:
    def __init__(self, output_folder: str):
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(parents=True, exist_ok=True)
        
    def generate_report(self, analysis_data: Dict, target_url: str, metrics: Dict = None) -> Dict:
        """Genera reporte HTML"""
        logger.info("Generando reporte HTML")
        
        if metrics is None:
            metrics = {
                'execution_date': datetime.now().strftime('%Y-%m-%d'),
                'start_time': 'N/A',
                'end_time': datetime.now().strftime('%H:%M:%S'),
                'execution_time': 'N/A',
                'modules_tested': len(analysis_data.get('test_cases', [])),
                'screenshots': 0,
                'total_tests': len(analysis_data.get('test_cases', []))
            }
        
        html_path = self._generate_html(analysis_data, target_url)
        
        logger.info(f"Reporte HTML generado: {html_path}")
        return {'html': html_path, 'pdf': None, 'audit': None}
    
    def _generate_html(self, analysis_data: Dict, target_url: str) -> str:
        """Genera reporte HTML"""
        template = self._get_template()
        
        report_data = {
            'target_url': target_url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'security_score': analysis_data.get('security_score', 0),
            'vulnerabilities': analysis_data.get('vulnerabilities', []),
            'frontend_vulnerabilities': analysis_data.get('frontend_vulnerabilities', []),
            'backend_vulnerabilities': analysis_data.get('backend_vulnerabilities', []),
            'total_vulnerabilities': analysis_data.get('total_vulnerabilities', 0),
            'critical_count': analysis_data.get('critical_count', 0),
            'high_count': analysis_data.get('high_count', 0),
            'medium_count': analysis_data.get('medium_count', 0),
            'low_count': analysis_data.get('low_count', 0),
            'frontend_critical': analysis_data.get('frontend_critical', 0),
            'frontend_high': analysis_data.get('frontend_high', 0),
            'backend_critical': analysis_data.get('backend_critical', 0),
            'backend_high': analysis_data.get('backend_high', 0),
            'recommendations': analysis_data.get('recommendations', []),
            'deployment_decision': analysis_data.get('deployment_decision', {}),
            'metrics': analysis_data.get('metrics', {}),
            'test_cases': analysis_data.get('test_cases', [])
        }
        
        html_content = template.render(**report_data)
        report_path = self.output_folder / 'security_report.html'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Reporte generado: {report_path}")
        return str(report_path)
    
    def _get_template(self) -> Template:
        """Retorna template HTML organizado por capas con cumplimiento"""
        template_str = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Auditoría de Seguridad - AI Pentest Agent</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; color: #333; }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 10px; margin-bottom: 30px; }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { font-size: 1.1em; opacity: 0.9; }
        
        .scorecard { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .score-item { background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
        .score-value { font-size: 3em; font-weight: bold; margin: 10px 0; }
        .score-label { color: #666; font-size: 0.9em; text-transform: uppercase; }
        
        .section { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 30px; }
        .section-title { font-size: 1.8em; margin-bottom: 20px; color: #667eea; border-bottom: 3px solid #667eea; padding-bottom: 10px; }
        
        .vulnerability { border-left: 4px solid #ccc; padding: 20px; margin-bottom: 20px; background: #f9f9f9; border-radius: 5px; }
        .vulnerability.critical { border-left-color: #d32f2f; }
        .vulnerability.high { border-left-color: #f57c00; }
        .vulnerability.medium { border-left-color: #fbc02d; }
        .vulnerability.low { border-left-color: #388e3c; }
        
        .vuln-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        .vuln-title { font-size: 1.3em; font-weight: bold; }
        .severity-badge { padding: 5px 15px; border-radius: 20px; color: white; font-weight: bold; font-size: 0.9em; }
        .severity-badge.critical { background: #d32f2f; }
        .severity-badge.high { background: #f57c00; }
        .severity-badge.medium { background: #fbc02d; color: #333; }
        .severity-badge.low { background: #388e3c; }
        
        .vuln-details { margin-top: 15px; }
        .vuln-section { margin-bottom: 15px; padding: 12px; background: white; border-radius: 5px; }
        .vuln-section-title { font-weight: bold; color: #667eea; margin-bottom: 8px; font-size: 0.95em; }
        .vuln-section-content { margin-left: 10px; line-height: 1.6; }
        .vuln-section-content p { margin-bottom: 8px; }
        
        .code-block { background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; margin: 10px 0; font-family: 'Courier New', monospace; font-size: 0.9em; }
        
        .test-details { background: #e8f4f8; border-left: 3px solid #2196f3; padding: 12px; margin: 10px 0; border-radius: 3px; }
        .test-details strong { color: #01579b; }
        
        .solution-box { background: #e8f5e9; border-left: 3px solid #4caf50; padding: 12px; margin: 10px 0; border-radius: 3px; }
        .solution-box strong { color: #2e7d32; }
        
        .evidence-box { background: #fff3e0; border-left: 3px solid #ff9800; padding: 12px; margin: 10px 0; border-radius: 3px; }
        .evidence-box strong { color: #e65100; }
        
        .layer-badge { display: inline-block; padding: 3px 10px; border-radius: 15px; font-size: 0.85em; margin-left: 10px; }
        .layer-frontend { background: #e1f5fe; color: #01579b; }
        .layer-backend { background: #f3e5f5; color: #4a148c; }
        .layer-infrastructure { background: #fff3e0; color: #e65100; }
        
        .recommendation { background: #e3f2fd; border-left: 4px solid #2196f3; padding: 15px; margin-bottom: 15px; border-radius: 5px; }
        .recommendation-priority { font-weight: bold; color: #2196f3; margin-bottom: 5px; }
        
        .deployment-decision { padding: 30px; border-radius: 10px; text-align: center; font-size: 1.2em; margin-bottom: 30px; }
        .deployment-decision.green { background: #c8e6c9; color: #2e7d32; }
        .deployment-decision.orange { background: #ffe0b2; color: #e65100; }
        .deployment-decision.red { background: #ffcdd2; color: #c62828; }
        .deployment-decision h2 { font-size: 2em; margin-bottom: 10px; }
        
        .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }
        .metric-item { background: #f5f5f5; padding: 15px; border-radius: 5px; }
        .metric-value { font-size: 1.5em; font-weight: bold; color: #667eea; }
        .metric-label { color: #666; font-size: 0.9em; }
        
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background: #667eea; color: white; }
        tr:hover { background: #f5f5f5; }
        
        .footer { text-align: center; padding: 20px; color: #666; margin-top: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ Auditoría de Seguridad Automatizada</h1>
            <p>AI Pentest Agent - Análisis de Vulnerabilidades</p>
            <p><strong>URL Objetivo:</strong> {{ target_url }}</p>
            <p><strong>Fecha:</strong> {{ timestamp }}</p>
        </div>
        
        <div class="scorecard">
            <div class="score-item">
                <div class="score-label">Security Score</div>
                <div class="score-value" style="color: {% if security_score >= 80 %}#4caf50{% elif security_score >= 60 %}#ff9800{% else %}#f44336{% endif %}">
                    {{ security_score }}/100
                </div>
            </div>
            <div class="score-item">
                <div class="score-label">Vulnerabilidades Críticas</div>
                <div class="score-value" style="color: #d32f2f;">{{ critical_count }}</div>
            </div>
            <div class="score-item">
                <div class="score-label">Vulnerabilidades Altas</div>
                <div class="score-value" style="color: #f57c00;">{{ high_count }}</div>
            </div>
            <div class="score-item">
                <div class="score-label">Total Vulnerabilidades</div>
                <div class="score-value" style="color: #667eea;">{{ total_vulnerabilities }}</div>
            </div>
        </div>
        
        <div class="section" style="margin-bottom: 30px;">
            <h2 class="section-title">📊 Resumen por Capas</h2>
            <div class="metrics-grid">
                <div class="metric-item">
                    <div class="metric-label">🎨 Frontend</div>
                    <div class="metric-value" style="color: #667eea;">{{ frontend_vulnerabilities|length }}</div>
                    <p style="font-size: 0.85em; margin-top: 5px;">🔴 {{ frontend_critical }} Críticas | 🟠 {{ frontend_high }} Altas</p>
                </div>
                <div class="metric-item">
                    <div class="metric-label">⚙️ Backend/API</div>
                    <div class="metric-value" style="color: #f57c00;">{{ backend_vulnerabilities|length }}</div>
                    <p style="font-size: 0.85em; margin-top: 5px;">🔴 {{ backend_critical }} Críticas | 🟠 {{ backend_high }} Altas</p>
                </div>
            </div>
        </div>
        
        <div class="deployment-decision {{ deployment_decision.color }}">
            <h2>{{ deployment_decision.recommendation }}</h2>
            <p>{{ deployment_decision.reason }}</p>
        </div>
        
        <div class="section">
            <h2 class="section-title">📊 Resumen Ejecutivo</h2>
            <p>Se realizó un análisis de seguridad automatizado sobre la aplicación web objetivo utilizando técnicas de pentesting basadas en OWASP Top 10.</p>
            <p style="margin-top: 15px;">El análisis identificó <strong>{{ total_vulnerabilities }}</strong> vulnerabilidades: <strong>{{ frontend_vulnerabilities|length }}</strong> en Frontend y <strong>{{ backend_vulnerabilities|length }}</strong> en Backend/API.</p>
            <p style="margin-top: 15px;">Score de seguridad: <strong>{{ security_score }}/100</strong></p>
        </div>
        
        <div class="section">
            <h2 class="section-title">🎨 PRUEBAS DE SEGURIDAD - FRONTEND</h2>
            <p style="margin-bottom: 20px;">Pruebas de seguridad aplicadas a la capa de presentación (interfaz de usuario).</p>
            
            {% set frontend_tests = [
                'XSS', 'DOM_XSS', 'TEMPLATE_INJECTION',
                'SECURITY_HEADERS', 'CORS', 'CLICKJACKING', 'CSRF', 'HTTPS_ENFORCEMENT',
                'TOKEN_STORAGE', 'SECURE_COOKIES', 'SENSITIVE_DATA_EXPOSURE',
                'COMPONENT_DETECTION', 'SERVER_INFO_DISCLOSURE'
            ] %}
            
            {% for test_type in frontend_tests %}
                {% set test_vulns = frontend_vulnerabilities|selectattr('type', 'equalto', test_type)|list %}
                {% set compliant = test_vulns|length == 0 %}
                
                <div class="vulnerability {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}" style="margin-bottom: 25px;">
                    <div class="vuln-header">
                        <div class="vuln-title">{{ test_type }} <span class="layer-badge layer-frontend">Frontend</span></div>
                        <span class="severity-badge {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}">
                            {% if compliant %}✅ CUMPLE{% else %}❌ NO CUMPLE{% endif %}
                        </span>
                    </div>
                    
                    <div class="vuln-details">
                        <div class="vuln-section">
                            <div class="vuln-section-title">1️⃣ Cumplimiento</div>
                            <div class="vuln-section-content">
                                <p><strong>Estado:</strong> {% if compliant %}✅ SI{% else %}❌ NO{% endif %}</p>
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">2️⃣ Descripción</div>
                            <div class="vuln-section-content">
                                {% if compliant %}
                                    <p>✅ La aplicación cumple con las medidas de seguridad para {{ test_type }}. No se detectaron vulnerabilidades.</p>
                                {% else %}
                                    <p>❌ {{ test_vulns[0].description }}</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">3️⃣ Endpoints Probados</div>
                            <div class="vuln-section-content">
                                {% if test_vulns %}
                                    {% set unique_endpoints = test_vulns|map(attribute='endpoint')|unique|list %}
                                    <ul style="margin-left: 20px;">
                                    {% for endpoint in unique_endpoints[:5] %}
                                        <li>{{ endpoint }}</li>
                                    {% endfor %}
                                    {% if unique_endpoints|length > 5 %}
                                        <li><em>... y {{ unique_endpoints|length - 5 }} endpoints más</em></li>
                                    {% endif %}
                                    </ul>
                                {% else %}
                                    <p>Todos los endpoints frontend fueron probados exitosamente.</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="test-details">
                            <strong>4️⃣ Descripción de la Prueba:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px;">{{ test_vulns[0].test_performed }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">Se verificó que la aplicación implementa correctamente las medidas de seguridad para {{ test_type }}.</p>
                            {% endif %}
                        </div>
                        
                        {% if test_vulns %}
                        <div class="evidence-box">
                            <strong>5️⃣ Detalle de la Prueba Aplicada:</strong>
                            <p style="margin-top: 8px;">{{ test_vulns[0].what_failed }}</p>
                            {% if test_vulns[0].payload %}
                                <p style="margin-top: 8px;"><strong>Payload utilizado:</strong></p>
                                <div class="code-block">{{ test_vulns[0].payload }}</div>
                            {% endif %}
                            <p style="margin-top: 8px;"><strong>Impacto:</strong> {{ test_vulns[0].impact }}</p>
                        </div>
                        {% endif %}
                        
                        <div class="solution-box">
                            <strong>6️⃣ Remediación Recomendada:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px; white-space: pre-line;">{{ test_vulns[0].remediation }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">✅ No se requiere acción. Continuar monitoreando.</p>
                            {% endif %}
                        </div>
                    </div>
                </div>
            {% endfor %}
        </div>
        
        <div class="section">
            <h2 class="section-title">⚙️ PRUEBAS DE SEGURIDAD - BACKEND/API</h2>
            <p style="margin-bottom: 20px;">Pruebas de seguridad aplicadas a la capa de lógica de negocio y APIs.</p>
            
            {% set backend_tests = [
                'SQL_INJECTION', 'BLIND_SQL_INJECTION', 'XXE',
                'IDOR', 'AUTH_BYPASS', 'PATH_TRAVERSAL',
                'BUSINESS_LOGIC', 'MASS_ASSIGNMENT',
                'SSRF', 'OPEN_REDIRECT',
                'SECURITY_HEADERS', 'CORS', 'HOST_HEADER_INJECTION',
                'USER_ENUMERATION', 'SERVER_INFO_DISCLOSURE', 'COMPONENT_DETECTION',
                'RATE_LIMITING', 'CSRF'
            ] %}
            
            {% for test_type in backend_tests %}
                {% set test_vulns = backend_vulnerabilities|selectattr('type', 'equalto', test_type)|list %}
                {% set compliant = test_vulns|length == 0 %}
                
                <div class="vulnerability {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}" style="margin-bottom: 25px;">
                    <div class="vuln-header">
                        <div class="vuln-title">{{ test_type }} <span class="layer-badge layer-backend">Backend/API</span></div>
                        <span class="severity-badge {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}">
                            {% if compliant %}✅ CUMPLE{% else %}❌ NO CUMPLE{% endif %}
                        </span>
                    </div>
                    
                    <div class="vuln-details">
                        <div class="vuln-section">
                            <div class="vuln-section-title">1️⃣ Cumplimiento</div>
                            <div class="vuln-section-content">
                                <p><strong>Estado:</strong> {% if compliant %}✅ SI{% else %}❌ NO{% endif %}</p>
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">2️⃣ Descripción</div>
                            <div class="vuln-section-content">
                                {% if compliant %}
                                    <p>✅ La aplicación cumple con las medidas de seguridad para {{ test_type }}. No se detectaron vulnerabilidades.</p>
                                {% else %}
                                    <p>❌ {{ test_vulns[0].description }}</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">3️⃣ Endpoints Probados</div>
                            <div class="vuln-section-content">
                                {% if test_vulns %}
                                    {% set unique_endpoints = test_vulns|map(attribute='endpoint')|unique|list %}
                                    <ul style="margin-left: 20px;">
                                    {% for endpoint in unique_endpoints[:5] %}
                                        <li>{{ endpoint }}</li>
                                    {% endfor %}
                                    {% if unique_endpoints|length > 5 %}
                                        <li><em>... y {{ unique_endpoints|length - 5 }} endpoints más</em></li>
                                    {% endif %}
                                    </ul>
                                {% else %}
                                    <p>Todos los endpoints backend/API fueron probados exitosamente.</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="test-details">
                            <strong>4️⃣ Descripción de la Prueba:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px;">{{ test_vulns[0].test_performed }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">Se verificó que la aplicación implementa correctamente las medidas de seguridad para {{ test_type }}.</p>
                            {% endif %}
                        </div>
                        
                        {% if test_vulns %}
                        <div class="evidence-box">
                            <strong>5️⃣ Detalle de la Prueba Aplicada:</strong>
                            <p style="margin-top: 8px;">{{ test_vulns[0].what_failed }}</p>
                            {% if test_vulns[0].payload %}
                                <p style="margin-top: 8px;"><strong>Payload utilizado:</strong></p>
                                <div class="code-block">{{ test_vulns[0].payload }}</div>
                            {% endif %}
                            <p style="margin-top: 8px;"><strong>Impacto:</strong> {{ test_vulns[0].impact }}</p>
                        </div>
                        {% endif %}
                        
                        <div class="solution-box">
                            <strong>6️⃣ Remediación Recomendada:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px; white-space: pre-line;">{{ test_vulns[0].remediation }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">✅ No se requiere acción. Continuar monitoreando.</p>
                            {% endif %}
                        </div>
                    </div>
                </div>
            {% endfor %}
        </div>
        
        <div class="section">
            <h2 class="section-title">🗄️ PRUEBAS DE SEGURIDAD - INFRAESTRUCTURA</h2>
            <p style="margin-bottom: 20px;">Pruebas de seguridad aplicadas a la capa de servidor e infraestructura.</p>
            
            {% set infra_tests = ['DIRECTORY_LISTING', 'BACKUP_FILES', 'HTTPS_ENFORCEMENT'] %}
            
            {% for test_type in infra_tests %}
                {% set test_vulns = (frontend_vulnerabilities + backend_vulnerabilities)|selectattr('type', 'equalto', test_type)|list %}
                {% set compliant = test_vulns|length == 0 %}
                
                <div class="vulnerability {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}" style="margin-bottom: 25px;">
                    <div class="vuln-header">
                        <div class="vuln-title">{{ test_type }} <span class="layer-badge layer-infrastructure">Infraestructura</span></div>
                        <span class="severity-badge {% if compliant %}low{% else %}{{ test_vulns[0].severity|lower }}{% endif %}">
                            {% if compliant %}✅ CUMPLE{% else %}❌ NO CUMPLE{% endif %}
                        </span>
                    </div>
                    
                    <div class="vuln-details">
                        <div class="vuln-section">
                            <div class="vuln-section-title">1️⃣ Cumplimiento</div>
                            <div class="vuln-section-content">
                                <p><strong>Estado:</strong> {% if compliant %}✅ SI{% else %}❌ NO{% endif %}</p>
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">2️⃣ Descripción</div>
                            <div class="vuln-section-content">
                                {% if compliant %}
                                    <p>✅ La infraestructura cumple con las medidas de seguridad para {{ test_type }}. No se detectaron vulnerabilidades.</p>
                                {% else %}
                                    <p>❌ {{ test_vulns[0].description }}</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="vuln-section">
                            <div class="vuln-section-title">3️⃣ Endpoints Probados</div>
                            <div class="vuln-section-content">
                                {% if test_vulns %}
                                    {% set unique_endpoints = test_vulns|map(attribute='endpoint')|unique|list %}
                                    <ul style="margin-left: 20px;">
                                    {% for endpoint in unique_endpoints[:5] %}
                                        <li>{{ endpoint }}</li>
                                    {% endfor %}
                                    {% if unique_endpoints|length > 5 %}
                                        <li><em>... y {{ unique_endpoints|length - 5 }} endpoints más</em></li>
                                    {% endif %}
                                    </ul>
                                {% else %}
                                    <p>Todos los endpoints de infraestructura fueron probados exitosamente.</p>
                                {% endif %}
                            </div>
                        </div>
                        
                        <div class="test-details">
                            <strong>4️⃣ Descripción de la Prueba:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px;">{{ test_vulns[0].test_performed }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">Se verificó que la infraestructura implementa correctamente las medidas de seguridad para {{ test_type }}.</p>
                            {% endif %}
                        </div>
                        
                        {% if test_vulns %}
                        <div class="evidence-box">
                            <strong>5️⃣ Detalle de la Prueba Aplicada:</strong>
                            <p style="margin-top: 8px;">{{ test_vulns[0].what_failed }}</p>
                            {% if test_vulns[0].payload %}
                                <p style="margin-top: 8px;"><strong>Payload utilizado:</strong></p>
                                <div class="code-block">{{ test_vulns[0].payload }}</div>
                            {% endif %}
                            <p style="margin-top: 8px;"><strong>Impacto:</strong> {{ test_vulns[0].impact }}</p>
                        </div>
                        {% endif %}
                        
                        <div class="solution-box">
                            <strong>6️⃣ Remediación Recomendada:</strong>
                            {% if test_vulns %}
                                <p style="margin-top: 8px; white-space: pre-line;">{{ test_vulns[0].remediation }}</p>
                            {% else %}
                                <p style="margin-top: 8px;">✅ No se requiere acción. Continuar monitoreando.</p>
                            {% endif %}
                        </div>
                    </div>
                </div>
            {% endfor %}
        </div>
        
        <div class="section" style="display:none;">
            <h2 class="section-title">🎨 Vulnerabilidades Frontend (Vista Antigua)</h2>
            {% if frontend_vulnerabilities %}
                <p style="margin-bottom: 20px;"><strong>Total:</strong> {{ frontend_vulnerabilities|length }} | <strong>Críticas:</strong> {{ frontend_critical }} | <strong>Altas:</strong> {{ frontend_high }}</p>
                
                {% set critical_vulns = frontend_vulnerabilities|selectattr('severity', 'equalto', 'Critical')|list %}
                {% set high_vulns = frontend_vulnerabilities|selectattr('severity', 'equalto', 'High')|list %}
                {% set medium_vulns = frontend_vulnerabilities|selectattr('severity', 'equalto', 'Medium')|list %}
                
                {% if critical_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #d32f2f; margin-bottom: 15px; font-size: 1.3em;">🔴 CRÍTICAS ({{ critical_vulns|length }})</h3>
                    {% for vuln in critical_vulns %}
                    <div class="vulnerability critical">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-frontend">Frontend</span></div>
                            <span class="severity-badge critical">CRITICAL</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                
                {% if high_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #f57c00; margin-bottom: 15px; font-size: 1.3em;">🟠 ALTAS ({{ high_vulns|length }})</h3>
                    {% for vuln in high_vulns %}
                    <div class="vulnerability high">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-frontend">Frontend</span></div>
                            <span class="severity-badge high">HIGH</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                
                {% if medium_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #fbc02d; margin-bottom: 15px; font-size: 1.3em;">🟡 MEDIAS ({{ medium_vulns|length }})</h3>
                    {% for vuln in medium_vulns %}
                    <div class="vulnerability medium">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-frontend">Frontend</span></div>
                            <span class="severity-badge medium">MEDIUM</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            {% else %}
                <p>✅ No se detectaron vulnerabilidades Frontend.</p>
            {% endif %}
        </div>
        
        <div class="section" style="display:none;">
            <h2 class="section-title">⚙️ Vulnerabilidades Backend/API (Vista Antigua)</h2>
            {% if backend_vulnerabilities %}
                <p style="margin-bottom: 20px;"><strong>Total:</strong> {{ backend_vulnerabilities|length }} | <strong>Críticas:</strong> {{ backend_critical }} | <strong>Altas:</strong> {{ backend_high }}</p>
                
                {% set critical_vulns = backend_vulnerabilities|selectattr('severity', 'equalto', 'Critical')|list %}
                {% set high_vulns = backend_vulnerabilities|selectattr('severity', 'equalto', 'High')|list %}
                {% set medium_vulns = backend_vulnerabilities|selectattr('severity', 'equalto', 'Medium')|list %}
                
                {% if critical_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #d32f2f; margin-bottom: 15px; font-size: 1.3em;">🔴 CRÍTICAS ({{ critical_vulns|length }})</h3>
                    {% for vuln in critical_vulns %}
                    <div class="vulnerability critical">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-backend">Backend/API</span></div>
                            <span class="severity-badge critical">CRITICAL</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint API:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método HTTP:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                
                {% if high_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #f57c00; margin-bottom: 15px; font-size: 1.3em;">🟠 ALTAS ({{ high_vulns|length }})</h3>
                    {% for vuln in high_vulns %}
                    <div class="vulnerability high">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-backend">Backend/API</span></div>
                            <span class="severity-badge high">HIGH</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint API:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método HTTP:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                
                {% if medium_vulns %}
                <div style="margin-bottom: 30px;">
                    <h3 style="color: #fbc02d; margin-bottom: 15px; font-size: 1.3em;">🟡 MEDIAS ({{ medium_vulns|length }})</h3>
                    {% for vuln in medium_vulns %}
                    <div class="vulnerability medium">
                        <div class="vuln-header">
                            <div class="vuln-title">{{ vuln.type }} <span class="layer-badge layer-backend">Backend/API</span></div>
                            <span class="severity-badge medium">MEDIUM</span>
                        </div>
                        <div class="vuln-details">
                            <div class="vuln-section">
                                <div class="vuln-section-title">📍 Ubicación</div>
                                <div class="vuln-section-content">
                                    <p><strong>Endpoint API:</strong> {{ vuln.endpoint }}</p>
                                    <p><strong>Método HTTP:</strong> {{ vuln.method }}</p>
                                    <p><strong>Categoría OWASP:</strong> {{ vuln.category }}</p>
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">🔍 Descripción</div>
                                <div class="vuln-section-content"><p>{{ vuln.description }}</p></div>
                            </div>
                            <div class="test-details">
                                <strong>🧪 Prueba Realizada:</strong>
                                <p style="margin-top: 8px;">{{ vuln.test_performed }}</p>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">❌ Qué Falló</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.what_failed }}</p>
                                    {% if vuln.payload %}<p><strong>Payload:</strong></p><div class="code-block">{{ vuln.payload }}</div>{% endif %}
                                </div>
                            </div>
                            <div class="vuln-section">
                                <div class="vuln-section-title">⚠️ Impacto</div>
                                <div class="vuln-section-content">
                                    <p>{{ vuln.impact }}</p>
                                    <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}/10</p>
                                </div>
                            </div>
                            <div class="solution-box">
                                <strong>✅ Remediación:</strong>
                                <p style="margin-top: 8px;">{{ vuln.remediation }}</p>
                            </div>
                            <div class="evidence-box">
                                <strong>📸 Evidencia:</strong>
                                <p style="margin-top: 8px;">{{ vuln.evidence_name }}</p>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            {% else %}
                <p>✅ No se detectaron vulnerabilidades Backend/API.</p>
            {% endif %}
        </div>
        
        <div class="section">
            <h2 class="section-title">💡 Recomendaciones Priorizadas</h2>
            {% for rec in recommendations %}
            <div class="recommendation">
                <div class="recommendation-priority">Prioridad {{ rec.priority }} - {{ rec.severity }}</div>
                <p><strong>{{ rec.type }}</strong> ({{ rec.count }} ocurrencias)</p>
                <p>{{ rec.recommendation }}</p>
            </div>
            {% endfor %}
        </div>
        
        <div class="section">
            <h2 class="section-title">📝 Conclusiones</h2>
            <p>El análisis automatizado de seguridad ha completado exitosamente la evaluación de la aplicación web.</p>
            {% if critical_count > 0 or high_count > 3 %}
            <p style="margin-top: 15px; color: #d32f2f;"><strong>⚠️ ATENCIÓN:</strong> Se recomienda NO desplegar a producción hasta resolver las vulnerabilidades críticas y de alta severidad identificadas.</p>
            {% elif high_count > 0 %}
            <p style="margin-top: 15px; color: #f57c00;"><strong>⚠️ PRECAUCIÓN:</strong> Se recomienda revisar y resolver las vulnerabilidades de alta severidad antes del despliegue.</p>
            {% else %}
            <p style="margin-top: 15px; color: #4caf50;"><strong>✅ APROBADO:</strong> La aplicación cumple con los estándares mínimos de seguridad para despliegue a producción.</p>
            {% endif %}
        </div>
        
        <div class="footer">
            <p>Reporte generado por AI Pentest Agent | {{ timestamp }}</p>
            <p>© 2024 2bcore - Auditoría de Seguridad Automatizada</p>
        </div>
    </div>
</body>
</html>
        '''
        return Template(template_str)
