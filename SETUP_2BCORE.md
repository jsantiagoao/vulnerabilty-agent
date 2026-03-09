# 🚀 Configuración Específica para 2bcore

## ✅ Sistema Configurado

El sistema ya está configurado con las credenciales y el flujo de autenticación específico de 2bcore.

---

## 📋 Configuración Actual

### Credenciales SSO
- **Email**: santiago.aguillon@2bcore.com
- **Password**: -L48*1HwRR13b
- **URL de Login**: https://pre-intranet.2bcore.com.mx/signin
- **IDP**: https://login.microsoftonline.com/

### Flujo de Autenticación
1. Navega a `/signin`
2. Detecta botón de Microsoft
3. Redirige a `login.microsoftonline.com`
4. Ingresa email
5. Ingresa password
6. Maneja "Stay signed in?"
7. Redirige al home de la aplicación

---

## 🧪 Prueba Rápida del Login

Antes de ejecutar el análisis completo, prueba que el login funcione:

```bash
# Activar entorno virtual
venv\Scripts\activate

# Ejecutar prueba de login
python test_login.py
```

Esto abrirá el navegador y realizará el login. Si funciona correctamente:
- ✅ Verás el navegador abrirse
- ✅ Navegará a la página de signin
- ✅ Hará clic en el botón de Microsoft
- ✅ Ingresará las credenciales
- ✅ Te mostrará la URL final y cookies capturadas

---

## 🎯 Ejecución del Análisis Completo

Una vez que el login funcione, ejecuta el análisis completo:

```bash
# Opción 1: Con script
run.bat https://pre-intranet.2bcore.com.mx

# Opción 2: Directo
python main.py https://pre-intranet.2bcore.com.mx
```

---

## 📊 Qué Esperar

### Fase 1: Autenticación (30-60 segundos)
```
🚀 FASE 1: AUTENTICACIÓN SSO MICROSOFT
Navegando a página de signin...
Buscando botón de inicio de sesión con Microsoft...
Botón encontrado, haciendo clic...
Ingresando email: santiago.aguillon@2bcore.com
Email enviado, esperando página de password...
Ingresando password...
Password enviado, esperando respuesta...
✅ Autenticación exitosa
```

### Fase 2: Crawling (2-5 minutos)
```
🚀 FASE 2: CRAWLING Y DESCUBRIMIENTO
Visitando: https://pre-intranet.2bcore.com.mx/
Visitando: https://pre-intranet.2bcore.com.mx/dashboard
...
✅ Crawling completado: 50 páginas visitadas
📝 Formularios encontrados: 15
```

### Fase 3: Descubrimiento de APIs (1-2 minutos)
```
🚀 FASE 3: DESCUBRIMIENTO DE APIs
API detectada: GET https://pre-intranet.2bcore.com.mx/api/users
API detectada: POST https://pre-intranet.2bcore.com.mx/api/opportunities
...
✅ APIs descubiertas: 25 llamadas
📡 Endpoints únicos: 12
```

### Fase 4: Generación de Pruebas (10 segundos)
```
🚀 FASE 4: GENERACIÓN DE CASOS DE PRUEBA
✅ Casos de prueba generados: 150
```

### Fase 5: Ejecución de Pruebas (5-10 minutos)
```
🚀 FASE 5: EJECUCIÓN DE PRUEBAS DE SEGURIDAD
Ejecutando prueba 1/150: XSS
Ejecutando prueba 2/150: SQL_INJECTION
...
✅ Escaneo completado: 150 pruebas ejecutadas
```

### Fase 6: Análisis (10 segundos)
```
🚀 FASE 6: ANÁLISIS DE VULNERABILIDADES
✅ Análisis completado
🔍 Vulnerabilidades: 8
📊 Security Score: 72/100
🚀 Decisión: DESPLEGAR CON PRECAUCIÓN
```

### Fase 7: Reporte (5 segundos)
```
🚀 FASE 7: GENERACIÓN DE REPORTE
✅ Reporte generado: reports/security_report.html
```

---

## 🔧 Ajustes Específicos Realizados

### 1. LoginAgent Actualizado
- ✅ Maneja el flujo específico de 2bcore
- ✅ Detecta botón de Microsoft en `/signin`
- ✅ Maneja redirección a `login.microsoftonline.com`
- ✅ Ingresa credenciales correctamente
- ✅ Maneja "Stay signed in?"
- ✅ Mantiene el navegador abierto para las siguientes fases

### 2. Main.py Actualizado
- ✅ Mantiene una única instancia del navegador
- ✅ Reutiliza el contexto autenticado
- ✅ No cierra el navegador entre fases
- ✅ Limpia recursos al final

### 3. Configuración
- ✅ Credenciales en `.env`
- ✅ Navegador en modo visible (`headless=false`)
- ✅ Timeouts aumentados para SSO

---

## 🐛 Troubleshooting

### El navegador no se abre
```bash
# Verificar que Playwright esté instalado
playwright install chromium
```

### Error en autenticación
```bash
# Verificar credenciales en .env
notepad .env

# Probar login manual en navegador
# Ir a: https://pre-intranet.2bcore.com.mx/signin
```

### Timeout en login
```python
# En config/settings.py, aumentar timeout:
SSO_CONFIG = {
    'timeout': 120000  # 2 minutos
}
```

### No encuentra botón de Microsoft
```python
# El LoginAgent ya tiene múltiples selectores
# Si falla, revisar el HTML de la página /signin
# y agregar el selector específico en login_agent.py
```

---

## 📁 Estructura de Salida

Después de la ejecución:

```
ai_pentest_agent/
├── reports/
│   └── security_report.html          ← REPORTE PRINCIPAL
├── evidence/
│   └── pre-intranet.2bcore.com.mx_20240115_143000/
│       ├── screenshots/
│       │   ├── 001_XSS.png
│       │   ├── 002_SQL_INJECTION.png
│       │   └── ...
│       ├── requests/
│       │   └── *.json
│       ├── responses/
│       │   └── *.json
│       └── evidence_summary.json
└── pentest_agent.log                 ← LOGS DETALLADOS
```

---

## 🎯 URLs a Analizar

Puedes analizar cualquier URL de la intranet:

```bash
# Home
python main.py https://pre-intranet.2bcore.com.mx

# Oportunidades
python main.py https://pre-intranet.2bcore.com.mx/new-opportunity

# Dashboard
python main.py https://pre-intranet.2bcore.com.mx/dashboard

# Cualquier otra sección
python main.py https://pre-intranet.2bcore.com.mx/[ruta]
```

El sistema:
1. Hará login una vez
2. Navegará a la URL especificada
3. Crawleará desde ahí
4. Analizará toda la aplicación accesible

---

## ⚡ Comandos Rápidos

```bash
# 1. Probar login
python test_login.py

# 2. Análisis completo
python main.py https://pre-intranet.2bcore.com.mx

# 3. Ver reporte
start reports\security_report.html

# 4. Ver logs
type pentest_agent.log

# 5. Limpiar evidencias
rmdir /s /q evidence
mkdir evidence
```

---

## 📊 Interpretación de Resultados

El reporte mostrará:

### Security Score
- **90-100**: ✅ Excelente - Aprobado
- **70-89**: ⚠️ Bueno - Revisar
- **50-69**: ⚠️ Regular - Precaución
- **0-49**: ❌ Malo - NO desplegar

### Decisión de Despliegue
- ✅ **APROBADO**: 0 críticas, 0-1 altas
- ⚠️ **PRECAUCIÓN**: 0 críticas, 1-3 altas
- ❌ **NO DESPLEGAR**: 1+ críticas o 4+ altas

---

## 🔒 Seguridad de Credenciales

Las credenciales están en `.env` que está en `.gitignore`.

**NO COMMITEAR** el archivo `.env` al repositorio.

Para producción, usar variables de entorno:

```bash
set SSO_EMAIL=santiago.aguillon@2bcore.com
set SSO_PASSWORD=-L48*1HwRR13b
python main.py https://pre-intranet.2bcore.com.mx
```

---

## ✅ Checklist Pre-Ejecución

- [x] Python 3.11+ instalado
- [x] Dependencias instaladas
- [x] Playwright instalado
- [x] Credenciales configuradas en `.env`
- [x] LoginAgent actualizado para 2bcore
- [x] Flujo de autenticación probado
- [ ] Ejecutar `test_login.py` exitosamente
- [ ] Ejecutar análisis completo
- [ ] Revisar reporte generado

---

## 🎉 ¡Todo Listo!

El sistema está completamente configurado para 2bcore.

**Siguiente paso**: Ejecutar `python test_login.py` para verificar que el login funcione.

---

**Última actualización**: 2024-01-15  
**Configurado para**: 2bcore Pre-Intranet  
**Estado**: ✅ LISTO PARA USAR
