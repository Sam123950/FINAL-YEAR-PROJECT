@echo off
REM Medicinal Plant Identification - Auto Startup Script
REM This script starts the Flask application automatically

cd /d "%~dp0"

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start the Flask application
python app.py

REM Keep window open if there's an error
pause
