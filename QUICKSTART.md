# LiveSpeak Quick Start Guide

Get LiveSpeak up and running in minutes!

## Prerequisites

- Python 3.9 or higher
- Node.js 18+ (for web interface)
- Docker & Docker Compose (optional)
- CUDA 11.8+ (optional, for GPU support)

## Option 1: Local Development Setup

### 1. Clone and Install

```bash
cd LiveSpeak
pip install -r requirements.txt
```

### 2. Download Models

```bash
python scripts/download_models.py
```

This will download:
- Whisper models (tiny, base, small, medium)
- Wav2Vec 2.0 models
- Indic language models (optional)

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

### 4. Start Backend Service

```bash
python src/cloud/asr_service.py
```

The API will be available at `http://localhost:8000`

### 5. Start Web Interface (Optional)

```bash
cd web
npm install
npm run dev
```

The web interface will be available at `http://localhost:3000`

## Option 2: Docker Setup

### Quick Start with Docker Compose

```bash
# CPU-only version
docker-compose up -d

# GPU-enabled version
docker-compose --profile gpu up -d
```

This will start:
- LiveSpeak ASR Service (port 8000)
- WebSocket Server (port 8001)
- Redis (port 6379)
- Prometheus (port 9090)
- Grafana (port 3001)
- Web Interface (port 3000)

### Access Services

- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Grafana Dashboard**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## Option 3: Kubernetes Deployment

### Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Deploy resources
kubectl apply -f k8s/

# Check status
kubectl get pods -n livespeak
```

## Quick Test

### Test with Python

```python
from src.cloud.asr_engine import ASREngine

# Initialize engine
engine = ASREngine(model="whisper-base", language="en")

# Transcribe audio file
result = engine.transcribe("path/to/audio.wav")
print(result['text'])
```

### Test with API

```bash
# Upload and transcribe audio file
curl -X POST "http://localhost:8000/api/transcribe" \
  -F "file=@audio.wav" \
  -F "language=en"
```

### Test with Web Interface

1. Open http://localhost:3000
2. Click "Start Recording" to use microphone
3. Or upload an audio file
4. View real-time transcription

## Run Demo

```bash
python scripts/demo.py
```

This demonstrates:
- Cloud ASR processing
- Multilingual support
- Edge processing
- Performance metrics

## Run Benchmark

```bash
python scripts/benchmark.py
```

This measures:
- Latency (P50, P95, P99)
- Real-time Factor (RTF)
- Throughput

## Supported Languages

- English (en)
- Hindi (hi)
- Tamil (ta)
- Telugu (te)
- Malayalam (ml)
- Kannada (kn)
- Bengali (bn)
- Marathi (mr)

## Common Issues

### Issue: CUDA not available

**Solution**: Install CUDA 11.8+ or use CPU mode by setting `ENABLE_GPU=false`

### Issue: Microphone not working

**Solution**: Check browser permissions and ensure HTTPS or localhost

### Issue: Models not downloading

**Solution**: Check internet connection and disk space (models require ~5GB)

### Issue: Port already in use

**Solution**: Change ports in `.env` file or stop conflicting services

## Next Steps

- Read the full [README.md](README.md)
- Check [API Documentation](docs/API.md)
- Explore [Configuration Options](config/config.yaml)
- View [Performance Benchmarks](docs/BENCHMARKS.md)

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourusername/livespeak/issues
- Email: support@livespeak.ai
