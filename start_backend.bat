@echo off
REM Startup script for Django backend
REM Updated by GitHub Copilot 2025-08-18

echo [1/5] Activating virtual environment...
call .venv\Scripts\activate.bat 2>NUL
if %ERRORLEVEL% NEQ 0 (
    echo Virtual environment not found, continuing without activation...
)

echo [2/5] Installing required dependencies...
pip install pystache
pip install -r requirements.txt

echo [3/5] Applying migrations...
python api\manage.py migrate

echo [4/5] Collecting static files...
python api\manage.py collectstatic --noinput

echo [5/5] Starting development server...
echo.
echo ===========================================================
echo Django server running at http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo ===========================================================
echo.
python api\manage.py runserver 0.0.0.0:8002
