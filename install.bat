@echo off
echo ========================================
echo AI Pentest Agent - Instalacion Rapida
echo ========================================
echo.

echo [1/4] Creando entorno virtual...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo [2/4] Instalando dependencias...
pip install -r requirements.txt

echo.
echo [3/4] Instalando navegadores Playwright...
playwright install chromium

echo.
echo [4/4] Configurando variables de entorno...
if not exist .env (
    copy .env.example .env
    echo Archivo .env creado. Por favor edita .env con tus credenciales.
)

echo.
echo ========================================
echo Instalacion completada!
echo ========================================
echo.
echo Para ejecutar el sistema:
echo   1. Edita el archivo .env con tus credenciales
echo   2. Ejecuta: python main.py [URL]
echo.
echo Ejemplo:
echo   python main.py https://pre-intranet.2bcore.com.mx/new-opportunity
echo.
pause
