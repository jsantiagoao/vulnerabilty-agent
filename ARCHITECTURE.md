# 🏗️ Arquitectura del Sistema - AI Pentest Agent

## Visión General

El AI Pentest Agent es un sistema modular de pentesting automatizado que utiliza una arquitectura basada en agentes especializados que trabajan en conjunto para realizar un análisis de seguridad completo.

## Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         MAIN ORCHESTRATOR                        │
│                          (main.py)                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
        ┌───────▼────────┐       ┌───────▼────────┐
        │  Login Agent   │       │  Config/Utils  │
        │   (SSO Auth)   │       │   (Settings)   │
        └───────┬────────┘       └────────────────┘
                │
        ┌───────▼────────┐
        │ Browser Agent  │
        │  (Playwright)  │
        └───────┬────────┘
                │
        ┌───────┴────────┬────────────────┬──────────────┐
        │                │                │              │
┌───────▼────────┐ ┌─────▼──────┐ ┌──────▼──────┐ ┌────▼─────┐
│ Crawler Agent  │ │ API Disc.  │ │  Evidence   │ │ Scanner  │
│  (Web Crawl)   │ │  Agent     │ │  Collector  │ │  Agent   │
└───────┬────────┘ └─────┬──────┘ └──────┬──────┘ └────┬─────┘
        │                │                │              │
        └────────────────┴────────┬───────┴──────────────┘
                                  │
                         ┌────────▼────────┐
                         │  Test Generator │
                         │  (OWASP Tests)  │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │ Vulnerability   │
                         │   Analyzer      │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │     Report      │
                         │   Generator     │
                         └─────────────────┘
```

## Componentes Principales

### 1. Main Orchestrator (main.py)
**Responsabilidad**: Coordinar el flujo completo de pentesting

**Funciones**:
- Inicializar el sistema
- Coordinar la ejecución secuencial de agentes
- Manejar errores globales
- Generar métricas de ejecución
- Producir output final

**Flujo de Ejecución**:
```
1. Inicialización
2. Autenticación SSO
3. Crawling de aplicación
4. Descubrimiento de APIs
5. Generación de pruebas
6. Ejecución de escaneos
7. Análisis de vulnerabilidades
8. Generación de reporte
```

### 2. Login Agent
**Responsabilidad**: Autenticación con Microsoft SSO

**Tecnologías**:
- Playwright (automatización de navegador)
- OAuth2/OpenID Connect

**Proceso**:
```
1. Abrir navegador
2. Navegar a URL objetivo
3. Detectar botón SSO Microsoft
4. Completar flujo de autenticación
5. Capturar cookies y tokens
6. Mantener sesión activa
```

**Output**:
- Cookies de sesión
- Storage state
- Contexto de navegador autenticado

### 3. Crawler Agent
**Responsabilidad**: Exploración de la aplicación web

**Algoritmo**:
- Crawling recursivo con límite de profundidad
- Respeto a same-origin policy
- Extracción de formularios y enlaces

**Datos Recolectados**:
- URLs visitadas
- Formularios encontrados
- Inputs y parámetros
- Estructura de navegación

**Limitaciones**:
- Max depth: 3 niveles
- Max pages: 50 páginas
- Delay entre requests: 1 segundo

### 4. API Discovery Agent
**Responsabilidad**: Descubrimiento de endpoints API

**Técnica**:
- Interceptación de tráfico de red
- Análisis de requests XHR/Fetch
- Identificación de patrones API

**Detección**:
```javascript
// Patrones detectados:
- /api/*
- /rest/*
- /graphql
- /v1/*, /v2/*
- *.json
- XHR requests
- Fetch requests
```

**Output**:
- Lista de endpoints API
- Métodos HTTP utilizados
- Parámetros identificados
- Headers de autenticación

### 5. Security Test Generator
**Responsabilidad**: Generación de casos de prueba

**Categorías de Pruebas**:

#### OWASP Top 10:
1. **A01 - Broken Access Control**
   - IDOR (Insecure Direct Object Reference)
   - Path Traversal
   - Privilege Escalation

2. **A02 - Cryptographic Failures**
   - HTTPS Enforcement
   - Weak Encryption
   - Sensitive Data Exposure

3. **A03 - Injection**
   - SQL Injection
   - XSS (Cross-Site Scripting)
   - Command Injection
   - LDAP Injection

4. **A04 - Insecure Design**
   - Mass Assignment
   - Business Logic Flaws

5. **A05 - Security Misconfiguration**
   - Missing Security Headers
   - CORS Misconfiguration
   - Default Credentials
   - Directory Listing

6. **A06 - Vulnerable Components**
   - Outdated Libraries
   - Known CVEs

7. **A07 - Authentication Failures**
   - Weak Password Policy
   - Session Management
   - User Enumeration

8. **A08 - Data Integrity Failures**
   - Insecure Deserialization
   - CI/CD Pipeline Issues

9. **A09 - Logging & Monitoring**
   - Insufficient Logging
   - No Alerting

10. **A10 - SSRF**
    - Server-Side Request Forgery

#### Pruebas Adicionales:
- Token Storage (localStorage, sessionStorage)
- Rate Limiting
- Clickjacking
- CSRF
- Secure Cookies
- Server Information Disclosure
- XXE (XML External Entity)
- Open Redirect
- Host Header Injection

**Generación Inteligente**:
```python
# Para cada formulario:
for form in forms:
    for input in form.inputs:
        generate_xss_tests(input)
        generate_sql_injection_tests(input)
        generate_validation_tests(input)

# Para cada API:
for api in apis:
    generate_idor_tests(api)
    generate_mass_assignment_tests(api)
    generate_rate_limit_tests(api)
```

### 6. Security Scanner Agent
**Responsabilidad**: Ejecución de pruebas de seguridad

**Estrategia de Ejecución**:
- Ejecución secuencial con rate limiting
- Captura de requests/responses
- Detección de patrones de vulnerabilidad
- Manejo de errores y timeouts

**Técnicas de Detección**:

```python
# XSS Detection
if payload in response.text:
    vulnerability_detected()

# SQL Injection Detection
sql_errors = ['sql syntax', 'mysql', 'postgresql', 'ora-']
if any(error in response.text.lower() for error in sql_errors):
    vulnerability_detected()

# Security Headers
missing_headers = []
for header in REQUIRED_HEADERS:
    if header not in response.headers:
        missing_headers.append(header)
```

**Rate Limiting**:
- 2 segundos entre requests
- 3 reintentos en caso de error
- Timeout de 30 segundos

### 7. Evidence Collector
**Responsabilidad**: Captura de evidencias técnicas

**Evidencias Capturadas**:
1. **Screenshots**
   - Captura completa de página
   - Evidencia visual de vulnerabilidades
   - Formato PNG

2. **HTTP Requests**
   - Método HTTP
   - URL completa
   - Headers
   - Body/Payload
   - Formato JSON

3. **HTTP Responses**
   - Status code
   - Headers
   - Body (primeros 1000 caracteres)
   - Formato JSON

**Estructura de Almacenamiento**:
```
evidence/
└── domain_timestamp/
    ├── screenshots/
    │   ├── 001_XSS.png
    │   ├── 002_SQL_INJECTION.png
    │   └── 003_IDOR.png
    ├── requests/
    │   ├── 001_request.json
    │   ├── 002_request.json
    │   └── 003_request.json
    ├── responses/
    │   ├── 001_response.json
    │   ├── 002_response.json
    │   └── 003_response.json
    └── evidence_summary.json
```

### 8. Vulnerability Analyzer
**Responsabilidad**: Análisis y clasificación de vulnerabilidades

**Proceso de Análisis**:
```
1. Recibir resultados de escaneo
2. Filtrar vulnerabilidades confirmadas
3. Clasificar por severidad
4. Calcular CVSS score
5. Generar descripción técnica
6. Determinar impacto
7. Proponer remediación
8. Calcular security score
```

**Clasificación de Severidad**:
```python
CRITICAL (9-10): 
- SQL Injection
- RCE (Remote Code Execution)
- Authentication Bypass

HIGH (7-8):
- XSS
- IDOR
- CSRF
- Path Traversal

MEDIUM (4-6):
- Security Headers Missing
- CORS Misconfiguration
- Information Disclosure

LOW (1-3):
- Rate Limiting
- Minor Configuration Issues

INFO (0):
- Best Practices
- Recommendations
```

**Cálculo de Security Score**:
```python
initial_score = 100

for vulnerability in vulnerabilities:
    penalty = SEVERITY_PENALTIES[vulnerability.severity]
    security_score -= penalty

security_score = max(0, security_score)
```

**Decisión de Despliegue**:
```python
if critical_count > 0:
    return "NO DESPLEGAR"
elif high_count > 3:
    return "NO DESPLEGAR"
elif high_count > 0:
    return "DESPLEGAR CON PRECAUCIÓN"
elif security_score < 70:
    return "DESPLEGAR CON PRECAUCIÓN"
else:
    return "APROBADO PARA PRODUCCIÓN"
```

### 9. Report Generator
**Responsabilidad**: Generación de reporte HTML

**Secciones del Reporte**:

1. **Header**
   - Título del reporte
   - URL objetivo
   - Timestamp
   - Logo de la empresa

2. **Scorecard**
   - Security Score (0-100)
   - Conteo por severidad
   - Métricas visuales

3. **Decisión de Despliegue**
   - Recomendación clara
   - Justificación
   - Código de colores

4. **Resumen Ejecutivo**
   - Overview del análisis
   - Hallazgos principales
   - Conclusiones

5. **Métricas de Ejecución**
   - Casos de prueba ejecutados
   - Páginas crawleadas
   - APIs descubiertas
   - Tiempo de ejecución

6. **Vulnerabilidades Detectadas**
   - Detalle completo por vulnerabilidad
   - Endpoint afectado
   - Payload utilizado
   - Evidencia técnica
   - Screenshot
   - Impacto
   - Remediación

7. **Recomendaciones Priorizadas**
   - Ordenadas por severidad
   - Agrupadas por tipo
   - Pasos de remediación

8. **Conclusiones**
   - Resumen final
   - Decisión de despliegue
   - Próximos pasos

**Tecnología**:
- Jinja2 para templating
- HTML5 + CSS3
- Diseño responsive
- Código de colores por severidad

## Flujo de Datos

```
Input: URL objetivo
  ↓
[Login Agent] → Cookies + Session
  ↓
[Crawler Agent] → URLs + Forms
  ↓
[API Discovery] → API Endpoints
  ↓
[Test Generator] → Test Cases
  ↓
[Scanner Agent] → Scan Results
  ↓
[Evidence Collector] → Screenshots + Logs
  ↓
[Vulnerability Analyzer] → Vulnerabilities + Score
  ↓
[Report Generator] → HTML Report
  ↓
Output: security_report.html
```

## Tecnologías Utilizadas

### Core
- **Python 3.11+**: Lenguaje principal
- **Playwright**: Automatización de navegador
- **Requests**: HTTP client

### Reporting
- **Jinja2**: Template engine
- **HTML5/CSS3**: Frontend del reporte

### Containerización
- **Docker**: Containerización
- **Docker Compose**: Orquestación (futuro)

## Patrones de Diseño

### 1. Agent Pattern
Cada componente es un agente especializado con responsabilidad única.

### 2. Pipeline Pattern
Flujo secuencial de procesamiento de datos.

### 3. Strategy Pattern
Diferentes estrategias de prueba según el tipo de vulnerabilidad.

### 4. Factory Pattern
Generación dinámica de casos de prueba.

### 5. Observer Pattern
Recolección de evidencias durante la ejecución.

## Escalabilidad

### Horizontal
- Múltiples instancias del agente
- Distribución de URLs a escanear
- Queue-based architecture (futuro)

### Vertical
- Optimización de crawling
- Paralelización de pruebas
- Caching de resultados

## Seguridad del Sistema

### Protecciones Implementadas
- Rate limiting
- Timeout en requests
- Validación de URLs
- Sanitización de inputs
- Logging completo

### Datos Sensibles
- Credenciales en variables de entorno
- No almacenar passwords en logs
- Encriptación de evidencias (futuro)

## Monitoreo y Logging

### Niveles de Log
- INFO: Progreso normal
- WARNING: Situaciones anómalas
- ERROR: Errores recuperables
- CRITICAL: Errores fatales

### Métricas
- Tiempo de ejecución por fase
- Tasa de éxito de pruebas
- Vulnerabilidades por categoría
- Security score histórico

## Futuras Mejoras

1. **Integración con LLM**
   - Análisis de vulnerabilidades con GPT-4
   - Generación automática de exploits
   - Recomendaciones contextuales

2. **Dashboard Web**
   - Visualización en tiempo real
   - Histórico de escaneos
   - Comparación de resultados

3. **API REST**
   - Integración con CI/CD
   - Webhooks para notificaciones
   - API para consulta de resultados

4. **Machine Learning**
   - Detección de falsos positivos
   - Predicción de vulnerabilidades
   - Clasificación automática

5. **Integración con SIEM**
   - Envío de eventos a SIEM
   - Correlación con otros eventos
   - Alertas automáticas

---

**Versión**: 1.0.0  
**Última actualización**: 2024  
**Autor**: 2bcore Security Team
