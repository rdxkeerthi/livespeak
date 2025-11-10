#!/bin/bash

# LiveSpeak Setup Script

set -e

echo "======================================"
echo "LiveSpeak Setup"
echo "======================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo -e "${RED}Error: Python $required_version or higher is required${NC}"
    echo "Current version: $python_version"
    exit 1
fi
echo -e "${GREEN}✓ Python $python_version${NC}"

# Create virtual environment
echo ""
echo -e "${YELLOW}Creating virtual environment...${NC}"
if [ -d "venv" ]; then
    echo -e "${BLUE}Virtual environment already exists${NC}"
else
    python -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo ""
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate || source venv/Scripts/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Upgrade pip
echo ""
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install dependencies
echo ""
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create directories
echo ""
echo -e "${YELLOW}Creating directories...${NC}"
mkdir -p data/uploads
mkdir -p data/transcriptions
mkdir -p models/cache
mkdir -p logs
echo -e "${GREEN}✓ Directories created${NC}"

# Copy environment file
echo ""
echo -e "${YELLOW}Setting up environment file...${NC}"
if [ -f ".env" ]; then
    echo -e "${BLUE}.env file already exists${NC}"
else
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}Please edit .env file with your configuration${NC}"
fi

# Download models (optional)
echo ""
read -p "Do you want to download ASR models now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Downloading models...${NC}"
    python scripts/download_models.py
    echo -e "${GREEN}✓ Models downloaded${NC}"
else
    echo -e "${BLUE}Skipping model download${NC}"
    echo "You can download models later with: python scripts/download_models.py"
fi

# Setup web interface (optional)
echo ""
read -p "Do you want to setup the web interface? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if command -v npm &> /dev/null; then
        echo -e "${YELLOW}Installing web dependencies...${NC}"
        cd web
        npm install
        cd ..
        echo -e "${GREEN}✓ Web dependencies installed${NC}"
    else
        echo -e "${RED}npm not found. Please install Node.js to setup web interface${NC}"
    fi
else
    echo -e "${BLUE}Skipping web interface setup${NC}"
fi

# Run tests (optional)
echo ""
read -p "Do you want to run tests? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Running tests...${NC}"
    pip install pytest pytest-asyncio
    pytest tests/ -v
    echo -e "${GREEN}✓ Tests passed${NC}"
else
    echo -e "${BLUE}Skipping tests${NC}"
fi

echo ""
echo "======================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Start the backend: python src/cloud/asr_service.py"
echo "3. Start the web interface: cd web && npm run dev"
echo ""
echo "For more information, see:"
echo "  - README.md"
echo "  - QUICKSTART.md"
echo "  - docs/DEPLOYMENT.md"
echo ""
