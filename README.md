# 🛡️ AI Pentest Agent - Sistema de Pentesting Automatizado

Sistema automatizado de pruebas de seguridad (pentesting) basado en IA para aplicaciones web con autenticación SSO de Microsoft.

## 🎯 Características

- ✅ Autenticación automática con Microsoft SSO
- ✅ Crawling inteligente de aplicaciones web
- ✅ Descubrimiento automático de APIs
- ✅ Pruebas basadas en OWASP Top 10
- ✅ 18+ pruebas de seguridad adicionales
- ✅ Captura automática de evidencias
- ✅ Análisis de vulnerabilidades con IA
- ✅ Generación de reportes HTML profesionales
- ✅ Generación de reportes PDF con gráficas
- ✅ Score de seguridad y recomendaciones priorizadas
- ✅ Decisión automática de despliegue a producción

## 📋 Pruebas de Seguridad Implementadas

### OWASP Top 10
1. Broken Access Control (IDOR, Path Traversal)
2. Cryptographic Failures (HTTPS Enforcement)
3. Injection (XSS, SQL Injection)
4. Insecure Design (Mass Assignment)
5. Security Misconfiguration (Headers, CORS, Clickjacking)
6. Vulnerable Components
7. Identification & Authentication Failures
8. Software & Data Integrity Failures
9. Security Logging & Monitoring Failures
10. Server-Side Request Forgery (SSRF)

### Pruebas Adicionales
- Exposición de datos sensibles
- Almacenamiento inseguro de tokens
- Headers de seguridad
- Configuración CORS
- Rate Limiting
- Enumeración de usuarios
- Clickjacking
- CSRF
- Cookies seguras
- HTTPS enforcement
- Información de servidores expuesta
- Directory Listing
- Archivos de backup
- API Versioning
- XXE
- Open Redirect
- Host Header Injection

## 🏗️ Arquitectura

```
ai_pentest_agent/
├── main.py                          # Orquestador principal
├── agents/
│   ├── login_agent.py              # Autenticación SSO
│   ├── crawler_agent.py            # Crawling web
│   ├── api_discovery_agent.py      # Descubrimiento APIs
│   ├── test_generator.py           # Generación de pruebas
│   ├── scanner_agent.py            # Ejecución de pruebas
│   ├── evidence_collector.py       # Recolección de evidencias
│   ├── vulnerability_analyzer.py   # Análisis de vulnerabilidades
│   └── report_generator.py         # Generación de reportes
├── config/
│   └── settings.py                 # Configuración global
├── utils/
│   └── helpers.py                  # Utilidades comunes
├── evidence/                        # Evidencias capturadas
├── reports/                         # Reportes generados
└── templates/                       # Templates HTML
```

## 🚀 Instalación

### Requisitos Previos
- Python 3.11+
- pip
- Docker (opcional)

### Instalación Local

```bash
# Clonar repositorio
cd ai_pentest_agent

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Instalar navegadores de Playwright
playwright install chromium

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales
```

### Instalación con Docker

```bash
# Construir imagen
docker build -t ai-pentest-agent .

# Ejecutar contenedor
docker run -e SSO_EMAIL="tu-email@2bcore.com.mx" \
           -e SSO_PASSWORD="tu-password" \
           -v $(pwd)/reports:/app/reports \
           -v $(pwd)/evidence:/app/evidence \
           ai-pentest-agent https://pre-intranet.2bcore.com.mx/new-opportunity
```

## 💻 Uso

### Ejecución Básica

```bash
python main.py https://pre-intranet.2bcore.com.mx/new-opportunity
```

### Ejecución con Variables de Entorno

```bash
export SSO_EMAIL="tu-email@2bcore.com.mx"
export SSO_PASSWORD="tu-password"
python main.py https://pre-intranet.2bcore.com.mx/new-opportunity
```

### Ejecución Interactiva

Si no configuras las variables de entorno, el sistema te pedirá las credenciales:

```bash
python main.py https://pre-intranet.2bcore.com.mx/new-opportunity
Email SSO: tu-email@2bcore.com.mx
Password SSO: ********
```

## 📊 Reportes Generados

El sistema genera **dos tipos de reportes** automáticamente:

### 📄 Reporte HTML (Interactivo)
Reporte web con diseño moderno y navegación interactiva

### 📑 Reporte PDF (Profesional)
Reporte imprimible con estructura completa:

#### 1. Índice de Contenidos
Navegación completa del documento

#### 2. Resumen Ejecutivo y Score Cards
- **Score de Ejecución**: Casos de prueba, vulnerabilidades, tiempo
- **Score de Funcionamiento** (1-10): Estabilidad, Navegación, Consistencia
- **Score de Seguridad** (1-10): Headers, XSS, Control de Acceso, Almacenamiento
- **Score de UX** (1-10): Usabilidad, Claridad, Diseño Visual
- Incluye gráficas visuales para cada score

#### 3. Métricas de Ejecución
- Fecha y hora de ejecución
- Tiempo total
- Módulos probados
- Capturas de pantalla
- URL del sistema

#### 4. Análisis de Seguridad
- **4.1 OWASP Top 10**: Vulnerabilidades clasificadas
- **4.2 Pruebas Adicionales**: Otros hallazgos de seguridad

#### 5. Recomendaciones Priorizadas
- **Urgentes**: Críticas y Altas (acción inmediata)
- **Planeación**: Medias (corto plazo)
- **Futuras Implementaciones**: Bajas (mejoras futuras)

#### 6. Conclusiones y Decisión de Despliegue
- Tabla resumen de hallazgos
- Decisión: ✅ APROBADO / ⚠️ PRECAUCIÓN / ❌ NO DESPLEGAR
- Justificación detallada

### 📥 Instalación de Dependencias PDF

```bash
# Opción 1: Script automático
install_pdf_deps.bat

# Opción 2: Manual
pip install reportlab==4.0.7 Pillow==10.1.0 matplotlib==3.8.2
```

### 📁 Archivos Generados

```
reports/
├── security_report.html    # Reporte HTML interactivo
├── security_report.pdf     # Reporte PDF profesional
├── func_chart.png          # Gráfica de funcionamiento
├── sec_chart.png           # Gráfica de seguridad
└── ux_chart.png            # Gráfica de UX
```

### 1. Resumen Ejecutivo y Score Card
- Security Score (0-100)
- Conteo de vulnerabilidades por severidad
- Métricas de ejecución

### 2. Métricas de Ejecución
- Total de casos de prueba ejecutados
- Páginas crawleadas
- APIs descubiertas
- Tiempo de ejecución

### 3. Casos de Uso y Casos de Prueba
- Lista completa de pruebas ejecutadas
- Resultados por categoría

### 4. Análisis de Seguridad
- Vulnerabilidades OWASP Top 10
- Pruebas adicionales de seguridad
- Detalle técnico de cada vulnerabilidad

### 5. Bugs Identificados
- Descripción del bug
- Endpoint afectado
- Payload utilizado
- Evidencia técnica (screenshots, requests, responses)

### 6. Recomendaciones Priorizadas
- Ordenadas por severidad
- Pasos de remediación
- Impacto y riesgo

### 7. Conclusiones y Decisión de Despliegue
- ✅ APROBADO PARA PRODUCCIÓN
- ⚠️ DESPLEGAR CON PRECAUCIÓN
- ❌ NO DESPLEGAR

## 🔒 Consideraciones de Seguridad

⚠️ **IMPORTANTE**: Este sistema debe usarse ÚNICAMENTE en:
- Sistemas autorizados
- Entornos de prueba
- Con consentimiento explícito

### Restricciones Implementadas
- Rate limiting para evitar sobrecarga
- Registro completo de todas las acciones
- Payloads no destructivos
- Respeto a robots.txt (opcional)

## 📁 Estructura de Evidencias

```
evidence/
└── domain_timestamp/
    ├── screenshots/
    │   ├── 001_XSS.png
    │   ├── 002_SQL_INJECTION.png
    │   └── ...
    ├── requests/
    │   ├── 001_request.json
    │   └── ...
    ├── responses/
    │   ├── 001_response.json
    │   └── ...
    └── evidence_summary.json
```

## 🎨 Ejemplo de Reporte

El reporte incluye:
- 🎨 Diseño profesional con gradientes
- 📊 Gráficos y métricas visuales
- 🔴 Código de colores por severidad
- 📸 Screenshots de vulnerabilidades
- 💻 Bloques de código con syntax highlighting
- 📋 Tablas interactivas

## 🔧 Configuración Avanzada

### Modificar Profundidad de Crawling

```python
# En config/settings.py
CRAWLER_CONFIG = {
    'max_depth': 5,      # Aumentar profundidad
    'max_pages': 100,    # Más páginas
    'delay_between_requests': 500  # Más rápido
}
```

### Agregar Nuevos Payloads

```python
# En config/settings.py
XSS_PAYLOADS = [
    '<script>alert("XSS")</script>',
    # Agregar más payloads
]
```

### Personalizar Severidades

```python
# En config/settings.py
SEVERITY_LEVELS = {
    'CRITICAL': {'score': 10, 'color': '#d32f2f'},
    # Modificar scores
}
```

## 📈 Roadmap

- [ ] Integración con OWASP ZAP
- [ ] Soporte para más tipos de autenticación
- [ ] Análisis de APIs GraphQL
- [ ] Pruebas de APIs REST avanzadas
- [ ] Integración con LangChain para análisis con LLM
- [ ] Dashboard web en tiempo real
- [x] Exportación a PDF con gráficas
- [ ] Integración con JIRA para tickets automáticos

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto es propiedad de 2bcore y está destinado para uso interno.

## 👥 Autores

- **2bcore Security Team**
- Contacto: security@2bcore.com.mx

## 🆘 Soporte

Para soporte o preguntas:
- Email: security@2bcore.com.mx
- Issues: GitHub Issues

---

**⚠️ Disclaimer**: Este sistema es una herramienta de seguridad. El uso indebido puede ser ilegal. Úsalo solo en sistemas autorizados.



🔒 Pruebas de Seguridad por Capa
🎨 FRONTEND (13 pruebas)
XSS - Cross-Site Scripting

DOM_XSS - DOM-based XSS

TEMPLATE_INJECTION - Template Injection

CLICKJACKING - Clickjacking Protection

CSRF - Cross-Site Request Forgery

COMPONENT_DETECTION - Vulnerable Components

SENSITIVE_DATA_EXPOSURE - Sensitive Data Exposure

TOKEN_STORAGE - Insecure Token Storage

SECURE_COOKIES - Secure Cookies

DIRECTORY_LISTING - Directory Listing

BACKUP_FILES - Backup Files

SERVER_INFO_DISCLOSURE - Server Info Disclosure

HTTPS_ENFORCEMENT - HTTPS Enforcement

⚙️ BACKEND (19 pruebas)
SQL_INJECTION - SQL Injection

BLIND_SQL_INJECTION - Blind SQL Injection

XSS - Cross-Site Scripting

IDOR - Insecure Direct Object Reference

AUTH_BYPASS - Authentication Bypass

PATH_TRAVERSAL - Path Traversal

BUSINESS_LOGIC - Business Logic Flaws

MASS_ASSIGNMENT - Mass Assignment

SSRF - Server-Side Request Forgery

OPEN_REDIRECT - Open Redirect

SECURITY_HEADERS - Security Headers

CORS - CORS Misconfiguration

HOST_HEADER_INJECTION - Host Header Injection

USER_ENUMERATION - User Enumeration

SERVER_INFO_DISCLOSURE - Server Info Disclosure

COMPONENT_DETECTION - Vulnerable Components

RATE_LIMITING - Rate Limiting

CSRF - Cross-Site Request Forgery

XXE - XML External Entity

🏗️ INFRAESTRUCTURA (3 pruebas)
DIRECTORY_LISTING - Directory Listing

BACKUP_FILES - Backup Files

HTTPS_ENFORCEMENT - HTTPS Enforcement

Total: 35 tipos de pruebas únicas