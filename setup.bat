@echo off
REM LiveSpeak Setup Script for Windows

echo ======================================
echo LiveSpeak Setup for Windows
echo ======================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo [OK] Python found
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo [OK] pip upgraded
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed
echo.

REM Create directories
echo Creating directories...
if not exist data\uploads mkdir data\uploads
if not exist data\transcriptions mkdir data\transcriptions
if not exist models\cache mkdir models\cache
if not exist logs mkdir logs
echo [OK] Directories created
echo.

REM Copy environment file
echo Setting up environment file...
if exist .env (
    echo .env file already exists
) else (
    copy .env.example .env
    echo [OK] .env file created
    echo Please edit .env file with your configuration
)
echo.

echo ======================================
echo Setup Complete!
echo ======================================
echo.
echo Next steps:
echo 1. Edit .env file with your configuration
echo 2. Download models: python scripts\download_models.py
echo 3. Run backend: python run.py
echo 4. Run tests: pytest tests\
echo.
pause
