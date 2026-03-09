"""Analizador de vulnerabilidades con IA (OpenAI/Anthropic)"""
import json
from typing import Dict, List, Optional
from config.settings import AI_CONFIG
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class AIAnalyzer:
    def __init__(self):
        self.provider = AI_CONFIG['provider']
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Inicializa el cliente de IA"""
        try:
            if self.provider == 'openai':
                import openai
                api_key = AI_CONFIG['openai_api_key']
                if api_key:
                    self.client = openai.OpenAI(api_key=api_key)
                    logger.info("Cliente OpenAI inicializado")
            elif self.provider == 'anthropic':
                import anthropic
                api_key = AI_CONFIG['anthropic_api_key']
                if api_key:
                    self.client = anthropic.Anthropic(api_key=api_key)
                    logger.info("Cliente Anthropic inicializado")
        except Exception as e:
            logger.warning(f"No se pudo inicializar cliente de IA: {e}")
            self.client = None
    
    def analyze_vulnerability(self, vulnerability: Dict, context: Dict = None) -> Dict:
        """Analiza una vulnerabilidad con IA para obtener insights avanzados"""
        if not self.client:
            return vulnerability
        
        try:
            prompt = self._build_analysis_prompt(vulnerability, context)
            
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=AI_CONFIG['model'],
                    messages=[
                        {"role": "system", "content": "Eres un experto en seguridad de aplicaciones web. Analiza vulnerabilidades y proporciona insights técnicos detallados."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=AI_CONFIG['temperature'],
                    max_tokens=AI_CONFIG['max_tokens']
                )
                analysis = response.choices[0].message.content
            
            elif self.provider == 'anthropic':
                response = self.client.messages.create(
                    model=AI_CONFIG['model'],
                    max_tokens=AI_CONFIG['max_tokens'],
                    messages=[{"role": "user", "content": prompt}]
                )
                analysis = response.content[0].text
            
            # Parsear respuesta
            enhanced = self._parse_ai_response(analysis, vulnerability)
            logger.info(f"Análisis IA completado para {vulnerability['type']}")
            return enhanced
            
        except Exception as e:
            logger.error(f"Error en análisis IA: {e}")
            return vulnerability
    
    def _build_analysis_prompt(self, vuln: Dict, context: Dict = None) -> str:
        """Construye el prompt para análisis"""
        return f"""Analiza esta vulnerabilidad de seguridad:

Tipo: {vuln['type']}
Severidad: {vuln['severity']}
Endpoint: {vuln['endpoint']}
Payload: {vuln.get('payload', 'N/A')}
Respuesta: {vuln.get('evidence', {}).get('response_body', 'N/A')[:200]}

Proporciona en formato JSON:
1. "exploit_scenario": Escenario real de explotación
2. "business_impact": Impacto en el negocio
3. "advanced_remediation": Pasos técnicos detallados de remediación
4. "false_positive_likelihood": Probabilidad de falso positivo (0-100)
5. "exploitability_score": Facilidad de explotación (0-10)

Responde SOLO con JSON válido."""
    
    def _parse_ai_response(self, response: str, original: Dict) -> Dict:
        """Parsea la respuesta de IA"""
        try:
            # Extraer JSON de la respuesta
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end > start:
                ai_data = json.loads(response[start:end])
                original['ai_analysis'] = ai_data
        except:
            original['ai_analysis'] = {'raw_response': response[:500]}
        
        return original
    
    def generate_smart_payloads(self, endpoint: str, vulnerability_type: str) -> List[str]:
        """Genera payloads inteligentes basados en el contexto"""
        if not self.client:
            return []
        
        try:
            prompt = f"""Genera 5 payloads específicos para probar {vulnerability_type} en este endpoint:
{endpoint}

Considera:
- Tecnología probable (ASP.NET, Node.js, etc.)
- Contexto de la URL
- Evasión de WAF

Responde con lista JSON de payloads."""
            
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=AI_CONFIG['model'],
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    max_tokens=500
                )
                content = response.choices[0].message.content
            else:
                response = self.client.messages.create(
                    model=AI_CONFIG['model'],
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            
            # Extraer payloads
            start = content.find('[')
            end = content.rfind(']') + 1
            if start != -1 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.error(f"Error generando payloads: {e}")
        
        return []
    
    def detect_business_logic_flaws(self, endpoints: List[str], forms: List[Dict]) -> List[Dict]:
        """Detecta posibles fallas de lógica de negocio usando IA"""
        if not self.client:
            return []
        
        try:
            prompt = f"""Analiza estos endpoints y formularios para detectar posibles fallas de lógica de negocio:

Endpoints: {endpoints[:10]}
Formularios: {len(forms)} encontrados

Identifica:
1. Flujos de negocio que podrían ser manipulados
2. Validaciones faltantes
3. Race conditions potenciales
4. Manipulación de precios/cantidades

Responde con JSON array de posibles fallas."""
            
            if self.provider == 'openai':
                response = self.client.chat.completions.create(
                    model=AI_CONFIG['model'],
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.5,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
            else:
                response = self.client.messages.create(
                    model=AI_CONFIG['model'],
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            
            start = content.find('[')
            end = content.rfind(']') + 1
            if start != -1 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.error(f"Error detectando fallas de lógica: {e}")
        
        return []
