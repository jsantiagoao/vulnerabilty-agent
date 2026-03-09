"""Generador de reportes HTML"""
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
        
    def generate_report(self, analysis_data: Dict, target_url: str) -> str:
        """Genera reporte HTML completo"""
        logger.info("Generando reporte HTML")
        
        template = self._get_template()
        
        report_data = {
            'target_url': target_url,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'security_score': analysis_data.get('security_score', 0),
            'vulnerabilities': analysis_data.get('vulnerabilities', []),
            'total_vulnerabilities': analysis_data.get('total_vulnerabilities', 0),
            'critical_count': analysis_data.get('critical_count', 0),
            'high_count': analysis_data.get('high_count', 0),
            'medium_count': analysis_data.get('medium_count', 0),
            'low_count': analysis_data.get('low_count', 0),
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
        """Retorna template HTML"""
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
        .vuln-details p { margin-bottom: 10px; line-height: 1.6; }
        .vuln-details strong { color: #667eea; }
        
        .code-block { background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; margin: 10px 0; font-family: 'Courier New', monospace; }
        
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
        
        <!-- Scorecard -->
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
        
        <!-- Decisión de Despliegue -->
        <div class="deployment-decision {{ deployment_decision.color }}">
            <h2>{{ deployment_decision.recommendation }}</h2>
            <p>{{ deployment_decision.reason }}</p>
        </div>
        
        <!-- Resumen Ejecutivo -->
        <div class="section">
            <h2 class="section-title">📊 Resumen Ejecutivo</h2>
            <p>Se realizó un análisis de seguridad automatizado sobre la aplicación web objetivo utilizando técnicas de pentesting basadas en OWASP Top 10 y pruebas adicionales de seguridad.</p>
            <p style="margin-top: 15px;">El análisis identificó <strong>{{ total_vulnerabilities }}</strong> vulnerabilidades, de las cuales <strong>{{ critical_count }}</strong> son críticas y <strong>{{ high_count }}</strong> son de severidad alta.</p>
            <p style="margin-top: 15px;">El score de seguridad general es de <strong>{{ security_score }}/100</strong>.</p>
        </div>
        
        <!-- Métricas de Ejecución -->
        <div class="section">
            <h2 class="section-title">⚡ Métricas de Ejecución</h2>
            <div class="metrics-grid">
                <div class="metric-item">
                    <div class="metric-value">{{ test_cases|length }}</div>
                    <div class="metric-label">Casos de Prueba</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">{{ vulnerabilities|length }}</div>
                    <div class="metric-label">Vulnerabilidades</div>
                </div>
                <div class="metric-item">
                    <div class="metric-value">{{ medium_count + low_count }}</div>
                    <div class="metric-label">Riesgo Medio/Bajo</div>
                </div>
            </div>
        </div>
        
        <!-- Vulnerabilidades Detectadas -->
        <div class="section">
            <h2 class="section-title">🔍 Vulnerabilidades Detectadas</h2>
            {% if vulnerabilities %}
                {% for vuln in vulnerabilities %}
                <div class="vulnerability {{ vuln.severity|lower }}">
                    <div class="vuln-header">
                        <div class="vuln-title">{{ vuln.type }} - {{ vuln.category }}</div>
                        <span class="severity-badge {{ vuln.severity|lower }}">{{ vuln.severity }}</span>
                    </div>
                    <div class="vuln-details">
                        <p><strong>Endpoint:</strong> {{ vuln.endpoint }}</p>
                        <p><strong>Método:</strong> {{ vuln.method }}</p>
                        <p><strong>Descripción:</strong> {{ vuln.description }}</p>
                        <p><strong>Impacto:</strong> {{ vuln.impact }}</p>
                        <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}</p>
                        {% if vuln.payload %}
                        <p><strong>Payload Utilizado:</strong></p>
                        <div class="code-block">{{ vuln.payload }}</div>
                        {% endif %}
                        <p><strong>Remediación:</strong> {{ vuln.remediation }}</p>
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <p>✅ No se detectaron vulnerabilidades en el análisis.</p>
            {% endif %}
        </div>
        
        <!-- Recomendaciones Priorizadas -->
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
        
        <!-- Conclusiones -->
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
