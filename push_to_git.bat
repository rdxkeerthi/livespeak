@echo off
REM Push LiveSpeak to GitHub

echo ======================================
echo Push LiveSpeak to GitHub
echo ======================================
echo.

set REPO_URL=https://github.com/rdxkeerthi/livespeak.git

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git is not installed
    echo Please install Git from https://git-scm.com/download/win
    pause
    exit /b 1
)
echo [OK] Git found
echo.

REM Initialize git if not already initialized
if not exist .git (
    echo Initializing Git repository...
    git init
    echo [OK] Git initialized
) else (
    echo Git repository already initialized
)
echo.

REM Add remote if not exists
git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo Adding remote origin...
    git remote add origin %REPO_URL%
    echo [OK] Remote added
) else (
    echo Remote origin already exists
    git remote set-url origin %REPO_URL%
    echo [OK] Remote URL updated
)
echo.

REM Add all files
echo Adding files to Git...
git add .
echo [OK] Files added
echo.

REM Commit
echo Committing changes...
git commit -m "Initial commit: LiveSpeak - AI-Based Live Event Captioning System"
if errorlevel 1 (
    echo [WARNING] Nothing to commit or commit failed
)
echo.

REM Push to GitHub
echo Pushing to GitHub...
echo Repository: %REPO_URL%
echo.
git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo [ERROR] Push failed
    echo.
    echo Possible reasons:
    echo 1. Repository doesn't exist - Create it on GitHub first
    echo 2. Authentication failed - Set up Git credentials
    echo 3. Network issues
    echo.
    echo To set up authentication:
    echo   git config --global user.name "Your Name"
    echo   git config --global user.email "your.email@example.com"
    echo.
    echo For HTTPS: Use Personal Access Token
    echo For SSH: Set up SSH keys
    echo.
    pause
    exit /b 1
)

echo.
echo ======================================
echo [SUCCESS] Pushed to GitHub!
echo ======================================
echo.
echo Repository: %REPO_URL%
echo.
pause
