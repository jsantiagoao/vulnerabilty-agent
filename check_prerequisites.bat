@echo off
echo ========================================
echo Verificacion de Prerequisitos
echo AI Pentest Agent
echo ========================================
echo.

echo [1/5] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Python NO instalado
    echo.
    echo ACCION REQUERIDA:
    echo 1. Descargar Python 3.11+ desde: https://www.python.org/downloads/
    echo 2. Instalar marcando "Add Python to PATH"
    echo 3. Reiniciar CMD y ejecutar este script nuevamente
    echo.
    echo Ver INSTALL_MANUAL.md para instrucciones detalladas
    pause
    exit /b 1
) else (
    python --version
    echo [OK] Python instalado
)

echo.
echo [2/5] Verificando pip...
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] pip NO instalado
    echo Instalando pip...
    python -m ensurepip --upgrade
) else (
    echo [OK] pip instalado
)

echo.
echo [3/5] Verificando entorno virtual...
if exist venv\ (
    echo [OK] Entorno virtual existe
) else (
    echo [!] Entorno virtual NO existe
    echo Creando entorno virtual...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [X] Error creando entorno virtual
        pause
        exit /b 1
    )
    echo [OK] Entorno virtual creado
)

echo.
echo [4/5] Activando entorno virtual...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [X] Error activando entorno virtual
    pause
    exit /b 1
)
echo [OK] Entorno virtual activado

echo.
echo [5/5] Verificando dependencias...
pip show playwright >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Dependencias NO instaladas
    echo Instalando dependencias...
    echo.
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [X] Error instalando dependencias
        pause
        exit /b 1
    )
    echo.
    echo Instalando Chromium...
    playwright install chromium
    if %errorlevel% neq 0 (
        echo [X] Error instalando Chromium
        pause
        exit /b 1
    )
    echo [OK] Dependencias instaladas
) else (
    echo [OK] Dependencias ya instaladas
)

echo.
echo ========================================
echo VERIFICACION COMPLETADA
echo ========================================
echo.
echo Estado del sistema:
echo [OK] Python instalado
echo [OK] Entorno virtual creado
echo [OK] Entorno virtual activado
echo [OK] Dependencias instaladas
echo.
echo ========================================
echo SISTEMA LISTO PARA USAR
echo ========================================
echo.
echo Siguiente paso:
echo   1. Probar login: python test_login.py
echo   2. Analisis completo: python main.py https://pre-intranet.2bcore.com.mx
echo.
pause
