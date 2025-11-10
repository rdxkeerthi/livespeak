@echo off
REM LiveSpeak Test Runner for Windows

echo ======================================
echo LiveSpeak Test Suite
echo ======================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo [WARNING] Virtual environment not found
    echo Please run setup.bat first
)
echo.

REM Install test dependencies
echo Installing test dependencies...
pip install pytest pytest-asyncio pytest-cov -q
echo.

REM Run tests
echo ======================================
echo Running Unit Tests
echo ======================================
pytest tests\ -v --tb=short

echo.
echo ======================================
echo Running Tests with Coverage
echo ======================================
pytest tests\ --cov=src --cov-report=term-missing --cov-report=html

echo.
echo ======================================
echo Test Summary
echo ======================================
echo [OK] All tests completed
echo.
echo Coverage report generated in: htmlcov\index.html
echo.
pause
