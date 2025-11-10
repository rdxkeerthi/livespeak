# LiveSpeak API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. For production deployments, set `API_KEY_REQUIRED=true` in `.env`.

## Endpoints

### Health Check

Check service health status.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "asr_engine": "ready"
}
```

---

### Transcribe Audio

Transcribe an uploaded audio file.

**Endpoint:** `POST /api/transcribe`

**Parameters:**
- `file` (required): Audio file (WAV, MP3, FLAC, OGG, M4A)
- `language` (optional): Target language code (default: "en")
- `task` (optional): "transcribe" or "translate" (default: "transcribe")
- `model` (optional): Override default model

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/transcribe" \
  -F "file=@audio.wav" \
  -F "language=hi" \
  -F "task=transcribe"
```

**Response:**
```json
{
  "text": "Transcribed text here",
  "language": "hi",
  "latency_ms": 245.3,
  "audio_duration_s": 5.2,
  "rtf": 0.47,
  "model": "whisper-medium",
  "segments": [
    {
      "start": 0.0,
      "end": 2.5,
      "text": "First segment"
    }
  ]
}
```

---

### Get Supported Languages

Get list of supported languages.

**Endpoint:** `GET /api/languages`

**Response:**
```json
[
  {
    "code": "en",
    "name": "English",
    "supported": true
  },
  {
    "code": "hi",
    "name": "Hindi",
    "supported": true
  }
]
```

---

### Get Performance Metrics

Get current performance metrics.

**Endpoint:** `GET /api/metrics`

**Response:**
```json
{
  "total_requests": 1523,
  "avg_latency_ms": 267.5,
  "avg_rtf": 0.52,
  "active_streams": 3
}
```

---

### Reset Metrics

Reset performance metrics.

**Endpoint:** `POST /api/metrics/reset`

**Response:**
```json
{
  "status": "metrics reset"
}
```

---

### Get Available Models

Get list of available ASR models.

**Endpoint:** `GET /api/models`

**Response:**
```json
{
  "models": [
    {
      "id": "whisper-tiny",
      "name": "Whisper Tiny",
      "size": "39M",
      "languages": "multilingual",
      "speed": "very fast"
    },
    {
      "id": "whisper-medium",
      "name": "Whisper Medium",
      "size": "769M",
      "languages": "multilingual",
      "speed": "medium"
    }
  ]
}
```

---

## WebSocket API

### Real-time Audio Streaming

Stream audio for real-time transcription.

**Endpoint:** `ws://localhost:8001/ws/stream`

**Protocol:**
1. Client connects to WebSocket
2. Client sends binary audio chunks (Float32Array)
3. Server sends JSON transcription results

**Example (JavaScript):**
```javascript
const ws = new WebSocket('ws://localhost:8001/ws/stream');

ws.onopen = () => {
  console.log('Connected');
  
  // Send audio chunk
  const audioData = new Float32Array(4096);
  ws.send(audioData.buffer);
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log('Transcription:', result.text);
};
```

**Server Response:**
```json
{
  "text": "Partial transcription",
  "is_final": false,
  "confidence": 0.95,
  "latency_ms": 180
}
```

---

## Prometheus Metrics

Metrics are exposed at `/metrics` in Prometheus format.

**Endpoint:** `GET /metrics`

**Available Metrics:**
- `asr_requests_total` - Total number of requests
- `asr_latency_ms` - Processing latency histogram
- `asr_rtf` - Real-time factor gauge
- `asr_wer_percent` - Word Error Rate gauge
- `asr_active_streams` - Number of active streams
- `asr_throughput_total` - Total audio processed
- `asr_errors_total` - Total errors
- `system_cpu_percent` - CPU utilization
- `system_memory_mb` - Memory usage
- `system_gpu_percent` - GPU utilization
- `system_gpu_memory_mb` - GPU memory usage

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid audio file format"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Transcription failed: [error message]"
}
```

### 503 Service Unavailable
```json
{
  "detail": "ASR engine not initialized"
}
```

---

## Rate Limiting

Default rate limits:
- 60 requests per minute per IP
- 1000 requests per hour per IP

Configure in `.env`:
```
RATE_LIMIT_PER_MINUTE=60
```

---

## CORS

CORS is enabled for specified origins. Configure in `.env`:
```
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
```

---

## Examples

### Python

```python
import requests

# Transcribe audio file
with open('audio.wav', 'rb') as f:
    files = {'file': f}
    data = {'language': 'en'}
    response = requests.post(
        'http://localhost:8000/api/transcribe',
        files=files,
        data=data
    )
    result = response.json()
    print(result['text'])
```

### JavaScript

```javascript
// Transcribe audio file
const formData = new FormData();
formData.append('file', audioFile);
formData.append('language', 'en');

fetch('http://localhost:8000/api/transcribe', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data.text));
```

### cURL

```bash
# Transcribe audio
curl -X POST "http://localhost:8000/api/transcribe" \
  -F "file=@audio.wav" \
  -F "language=en"

# Get metrics
curl "http://localhost:8000/api/metrics"

# Get languages
curl "http://localhost:8000/api/languages"
```
