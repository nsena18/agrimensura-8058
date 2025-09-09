@echo off
cd /d "C:\xampp\htdocs\Agrimensura-8058"
call venv\Scripts\activate.bat
cd api
python manage.py runserver 0.0.0.0:8002