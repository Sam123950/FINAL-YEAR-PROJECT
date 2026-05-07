@echo off
REM ==============================================================
REM   MEDICINAL PLANT IDENTIFICATION - QUICK START
REM ==============================================================
REM This is the easiest way to start the application!
REM Just double-click this file to run everything.
REM ==============================================================

color 0A
cls

echo.
echo ====================================================
echo   MEDICINAL PLANT IDENTIFICATION SYSTEM
echo   Starting Application...
echo ====================================================
echo.

cd /d "%~dp0"

REM Check if virtual environment exists
if not exist ".venv" (
    echo.
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv .venv
    echo Then run: .venv\Scripts\pip.exe install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start the Flask application
echo.
echo ====================================================
echo   Flask Server Starting...
echo ====================================================
echo.
echo   OPEN YOUR BROWSER AND GO TO:
echo   http://127.0.0.1:5000
echo.
echo   PRESS CTRL+C TO STOP THE SERVER
echo.
echo ====================================================
echo.

python app.py

REM Keep window open if there's an error
pause
