@echo off
REM GitHub Repository Q&A System - Windows Run Script
REM This script helps you run the application easily

echo.
echo ===============================================
echo   GitHub Repository Q&A System
echo ===============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
python -c "import streamlit" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Dependencies not found. Installing...
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if Git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed or not in PATH
    echo Please install Git and try again
    pause
    exit /b 1
)

echo.
echo [INFO] Starting the application...
echo [INFO] The app will open in your default browser
echo [INFO] Press Ctrl+C to stop the application
echo.

REM Run the Streamlit app
streamlit run app.py

echo.
echo Application stopped.
pause
