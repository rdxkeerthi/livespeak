# Multi-stage Dockerfile for LiveSpeak

# Stage 1: Base image with Python dependencies
FROM python:3.9-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libsndfile1 \
    ffmpeg \
    portaudio19-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Application
FROM base as app

WORKDIR /app

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY .env.example .env

# Create necessary directories
RUN mkdir -p data/uploads data/transcriptions models/cache logs

# Expose ports
EXPOSE 8000 8001 9090

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run the application
CMD ["python", "-m", "uvicorn", "src.cloud.asr_service:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 3: GPU-enabled image
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04 as gpu

WORKDIR /app

# Install Python
RUN apt-get update && apt-get install -y \
    python3.9 \
    python3-pip \
    libsndfile1 \
    ffmpeg \
    portaudio19-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies with GPU support
RUN pip3 install --no-cache-dir -r requirements.txt
RUN pip3 install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY .env.example .env

# Create necessary directories
RUN mkdir -p data/uploads data/transcriptions models/cache logs

# Expose ports
EXPOSE 8000 8001 9090

# Run the application
CMD ["python3", "-m", "uvicorn", "src.cloud.asr_service:app", "--host", "0.0.0.0", "--port", "8000"]
