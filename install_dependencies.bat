@echo off
echo ================================================
echo Instalación de dependencias para Agrimensura-back
echo ================================================

echo.
echo [1/3] Verificando Python...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python no está disponible en el PATH.
    exit /b 1
)

echo.
echo [2/3] Instalando pystache y otras dependencias...
pip install pystache
pip install -r requirements.txt

echo.
echo [3/3] Verificando instalación...
python -c "import pystache; print('Pystache instalado correctamente: versión', pystache.__version__)"

echo.
echo ================================================
echo Instalación completada.
echo Ahora puedes ejecutar:
echo python api\manage.py runserver
echo ================================================
pause
