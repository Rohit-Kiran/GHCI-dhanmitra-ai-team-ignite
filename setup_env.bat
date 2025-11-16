@echo off
REM DhanMitra AI - Environment Setup Script for Windows
REM This script creates a virtual environment and installs all dependencies

echo 🚀 DhanMitra AI - Setting up environment...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Python is not installed. Please install Python 3.8 or higher.
    exit /b 1
)

REM Display Python version
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✅ Found %PYTHON_VERSION%
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

if not exist "venv\" (
    echo ❌ Error: Failed to create virtual environment.
    exit /b 1
)

echo ✅ Virtual environment created successfully
echo.

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo 📥 Installing dependencies from requirements.txt...
if exist requirements.txt (
    pip install -r requirements.txt
    echo ✅ All dependencies installed successfully
) else (
    echo ⚠️  Warning: requirements.txt not found. Skipping dependency installation.
)

echo.
echo 🎉 Setup complete!
echo.
echo To activate the environment in the future, run:
echo     venv\Scripts\activate
echo.
echo To deactivate the environment, run:
echo     deactivate
echo.

REM Verify installation
echo 🔍 Verifying installation...
python -c "try:; import pandas; import numpy; import sklearn; import sentence_transformers; import torch; print('✅ Core packages imported successfully');except ImportError as e:; print(f'⚠️  Warning: Some packages could not be imported: {e}')"

echo.
echo Ready to start training! Run:
echo     python src\train.py

pause
