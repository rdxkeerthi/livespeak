# LiveSpeak - Windows Setup Guide

## Quick Setup & Deployment to GitHub

### Step 1: Setup the Project

```powershell
# Run the setup script
.\setup.bat
```

This will:
- ✅ Check Python installation
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Create necessary directories
- ✅ Setup .env file

### Step 2: Run Tests

```powershell
# Run the test suite
.\run_tests.bat
```

### Step 3: Push to GitHub

```powershell
# Push to GitHub repository
.\push_to_git.bat
```

---

## Manual Setup (if scripts fail)

### 1. Install Python
Download Python 3.9+ from https://www.python.org/downloads/
Make sure to check "Add Python to PATH" during installation

### 2. Create Virtual Environment
```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Create Directories
```powershell
mkdir data\uploads
mkdir data\transcriptions
mkdir models\cache
mkdir logs
```

### 5. Configure Environment
```powershell
copy .env.example .env
# Edit .env with your settings
```

### 6. Run Tests
```powershell
pip install pytest pytest-asyncio
pytest tests\ -v
```

### 7. Push to GitHub
```powershell
git init
git add .
git commit -m "Initial commit: LiveSpeak"
git branch -M main
git remote add origin https://github.com/rdxkeerthi/livespeak.git
git push -u origin main
```

---

## Running the Application

### Backend Service
```powershell
# Activate virtual environment
venv\Scripts\activate

# Run the service
python run.py
```

Access at: http://localhost:8000

### Web Interface (Optional)
```powershell
cd web
npm install
npm run dev
```

Access at: http://localhost:3000

---

## Troubleshooting

### Python not found
- Install Python from https://www.python.org/downloads/
- Add Python to PATH in System Environment Variables

### pip not found
```powershell
python -m pip --version
# Use: python -m pip install instead of pip install
```

### Git not found
- Install Git from https://git-scm.com/download/win
- Restart terminal after installation

### GitHub Authentication
```powershell
# Set up Git credentials
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# For HTTPS: Use Personal Access Token when prompted
# For SSH: Set up SSH keys (recommended)
```

### Permission Errors
- Run PowerShell as Administrator
- Or use: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

---

## Quick Commands

```powershell
# Setup
.\setup.bat

# Test
.\run_tests.bat

# Run backend
python run.py

# Run demo
python scripts\demo.py

# Push to GitHub
.\push_to_git.bat
```

---

## GitHub Repository Setup

1. **Create Repository on GitHub**
   - Go to https://github.com/rdxkeerthi/livespeak
   - If it doesn't exist, create it (Public or Private)

2. **Authentication Options**

   **Option A: Personal Access Token (Recommended)**
   - Go to GitHub Settings → Developer settings → Personal access tokens
   - Generate new token with 'repo' scope
   - Use token as password when pushing

   **Option B: SSH Key**
   ```powershell
   ssh-keygen -t ed25519 -C "your.email@example.com"
   # Add ~/.ssh/id_ed25519.pub to GitHub SSH keys
   # Change remote URL:
   git remote set-url origin git@github.com:rdxkeerthi/livespeak.git
   ```

3. **Push to GitHub**
   ```powershell
   .\push_to_git.bat
   ```

---

## Verification

After setup, verify everything works:

```powershell
# 1. Check Python
python --version

# 2. Check virtual environment
venv\Scripts\activate

# 3. Check dependencies
pip list

# 4. Run tests
pytest tests\ -v

# 5. Run demo
python scripts\demo.py

# 6. Check Git
git status
```

---

## Next Steps

1. ✅ Setup complete
2. ✅ Tests passing
3. ✅ Pushed to GitHub
4. 📝 Edit README.md with your details
5. 🚀 Deploy to production (see docs/DEPLOYMENT.md)

---

## Support

- Documentation: See `docs/` folder
- Issues: https://github.com/rdxkeerthi/livespeak/issues
- Quick Start: See `QUICKSTART.md`
