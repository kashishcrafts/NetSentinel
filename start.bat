@echo off
REM NetSentinel setup and launch script for Windows

python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    exit /b 1
)

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -q -r requirements.txt

if not exist ".env" (
    echo Creating .env from .env.example...
    copy .env.example .env
)

echo Initializing database...
python init_db.py

echo Starting NetSentinel API server...
python run.py

pause
