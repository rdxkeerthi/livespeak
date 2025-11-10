#!/bin/bash

# LiveSpeak Test Runner Script

set -e

echo "======================================"
echo "LiveSpeak Test Suite"
echo "======================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python -m venv venv
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate || source venv/Scripts/activate

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -q -r requirements.txt
pip install -q pytest pytest-cov pytest-asyncio

echo ""
echo "======================================"
echo "Running Unit Tests"
echo "======================================"
pytest tests/ -v --tb=short

echo ""
echo "======================================"
echo "Running Tests with Coverage"
echo "======================================"
pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

echo ""
echo "======================================"
echo "Code Quality Checks"
echo "======================================"

# Check if flake8 is installed
if command -v flake8 &> /dev/null; then
    echo -e "${YELLOW}Running flake8...${NC}"
    flake8 src/ --max-line-length=100 --exclude=__pycache__,venv || true
else
    echo -e "${YELLOW}flake8 not installed, skipping...${NC}"
fi

# Check if black is installed
if command -v black &> /dev/null; then
    echo -e "${YELLOW}Running black (check only)...${NC}"
    black --check src/ || true
else
    echo -e "${YELLOW}black not installed, skipping...${NC}"
fi

echo ""
echo "======================================"
echo "Test Summary"
echo "======================================"
echo -e "${GREEN}✓ All tests completed${NC}"
echo ""
echo "Coverage report generated in: htmlcov/index.html"
echo ""
echo "To view coverage report:"
echo "  python -m http.server 8080 --directory htmlcov"
echo "  Then open: http://localhost:8080"
echo ""
