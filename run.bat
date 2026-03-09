@echo off
echo ========================================
echo AI Pentest Agent - Ejecucion
echo ========================================
echo.

if "%1"=="" (
    echo Error: URL objetivo requerida
    echo.
    echo Uso: run.bat [URL]
    echo Ejemplo: run.bat https://pre-intranet.2bcore.com.mx/new-opportunity
    echo.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
python main.py %1

pause
