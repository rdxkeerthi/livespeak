# LiveSpeak - Quick Setup & GitHub Push

## ⚠️ Python Installation Issue Detected

Your system has Python 3.12.5 installed but needs to be accessed via `py` command.

## 🚀 Quick Setup Steps

### Step 1: Install Minimal Dependencies (Fast)

```powershell
# Install minimal dependencies first
py -m pip install --upgrade pip
py -m pip install -r requirements-minimal.txt
```

### Step 2: Create Project Structure

```powershell
# Create necessary directories
mkdir data\uploads -Force
mkdir data\transcriptions -Force
mkdir models\cache -Force
mkdir logs -Force

# Copy environment file
copy .env.example .env
```

### Step 3: Run Basic Tests

```powershell
# Install test dependencies
py -m pip install pytest pytest-asyncio

# Run tests (some may fail without full dependencies)
py -m pytest tests\ -v -k "not asr_engine and not edge"
```

### Step 4: Push to GitHub

```powershell
# Initialize Git
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: LiveSpeak - AI-Based Live Event Captioning System"

# Add remote
git remote add origin https://github.com/rdxkeerthi/livespeak.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 📝 Important Notes

### Full Installation (Optional - Takes Time)

The full requirements.txt includes heavy ML libraries:
- PyTorch (~2GB)
- Transformers
- OpenAI Whisper
- Audio processing libraries

To install full dependencies later:
```powershell
py -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
py -m pip install -r requirements.txt
```

### Running Without Full Dependencies

You can still:
- ✅ View and edit all code
- ✅ Run basic tests
- ✅ Push to GitHub
- ✅ Review documentation
- ✅ Deploy infrastructure (Docker/K8s)

To run the full system, you'll need:
- Full dependencies installed
- Downloaded ASR models
- Sufficient disk space (~10GB)

### GitHub Authentication

When pushing, you'll need to authenticate:

**Option 1: Personal Access Token**
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic) with 'repo' scope
3. Use token as password when prompted

**Option 2: GitHub CLI**
```powershell
# Install GitHub CLI
winget install GitHub.cli

# Authenticate
gh auth login

# Push
gh repo create rdxkeerthi/livespeak --public --source=. --push
```

## ✅ Verification Checklist

- [ ] Python accessible via `py` command
- [ ] Minimal dependencies installed
- [ ] Project structure created
- [ ] Git initialized
- [ ] Committed changes
- [ ] Pushed to GitHub

## 🎯 Next Steps After Push

1. **Add README Badge**
   ```markdown
   ![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
   ![License](https://img.shields.io/badge/license-MIT-green.svg)
   ```

2. **Enable GitHub Actions** (optional)
   - CI/CD workflows are ready in `.github/workflows/`

3. **Set Up GitHub Pages** (optional)
   - For documentation hosting

4. **Install Full Dependencies** (when ready)
   ```powershell
   py -m pip install -r requirements.txt
   ```

## 🆘 Troubleshooting

### Git not found
```powershell
winget install Git.Git
# Restart terminal
```

### Permission denied
```powershell
# Run PowerShell as Administrator
```

### Authentication failed
- Use Personal Access Token instead of password
- Or set up SSH keys

### Large files warning
- Models and data are in .gitignore
- Only code and configs will be pushed

## 📞 Support

- Full Documentation: See `docs/` folder
- Quick Start: See `QUICKSTART.md`
- Windows Setup: See `WINDOWS_SETUP.md`
