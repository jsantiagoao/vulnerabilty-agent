@echo off
echo ========================================
echo AI Pentest Agent - Instalacion Mejorada
echo ========================================
echo.

echo [1/5] Verificando Python...
python --version
if errorlevel 1 (
    echo ERROR: Python no encontrado
    pause
    exit /b 1
)

echo.
echo [2/5] Creando entorno virtual...
if exist venv (
    echo Entorno virtual ya existe
) else (
    python -m venv venv
    echo Entorno virtual creado
)

echo.
echo [3/5] Activando entorno virtual...
call venv\Scripts\activate.bat

echo.
echo [4/5] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [5/5] Instalando navegadores Playwright...
playwright install chromium

echo.
echo ========================================
echo Instalacion completada exitosamente!
echo ========================================
echo.
echo Proximos pasos:
echo 1. Copiar .env.example a .env
echo 2. Configurar credenciales en .env
echo 3. (Opcional) Configurar API keys de IA
echo 4. Ejecutar: python main.py [URL]
echo.
echo Para ejecutar tests:
echo   pytest tests/ -v
echo.
pause
