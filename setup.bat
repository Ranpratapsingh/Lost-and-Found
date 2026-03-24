@echo off
REM Lost & Found Reunion - Quick Start Script for Windows
REM This script automates the setup and launch process

echo.
echo ================================
echo Lost & Found Reunion - Quick Start
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please visit: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✓ Python detected
echo.

REM Step 1: Install dependencies
echo Step 1: Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo ✓ Dependencies installed
echo.

REM Step 2: Run the application
echo Step 2: Starting Lost & Found Reunion...
echo.
echo The application will open at: http://localhost:8501
echo.

streamlit run src\app.py

pause
