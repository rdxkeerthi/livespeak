# LiveSpeak Architecture

## System Overview

LiveSpeak is a hybrid Edge-Cloud architecture designed for real-time speech recognition with low latency and high accuracy.

```
┌─────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Web Browser  │  │ Mobile App   │  │ IoT Device   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
│         └──────────────────┴──────────────────┘                   │
│                            │                                      │
└────────────────────────────┼──────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Load Balancer  │
                    └────────┬────────┘
                             │
┌────────────────────────────┼──────────────────────────────────────┐
│                       EDGE LAYER                                  │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │  Audio Preprocessing                                      │    │
│  │  ┌─────────┐  ┌──────────┐  ┌────────────────┐          │    │
│  │  │   VAD   │→ │  Noise   │→ │    Feature     │          │    │
│  │  │         │  │Suppression│  │  Extraction    │          │    │
│  │  └─────────┘  └──────────┘  └────────────────┘          │    │
│  └──────────────────────────────────────────────────────────┘    │
│                             │                                     │
│  ┌──────────────────────────▼──────────────────────────────┐    │
│  │  Edge AI Inference (SoC)                                │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │    │
│  │  │  Jetson  │  │  Coral   │  │Snapdragon│              │    │
│  │  │  Orin    │  │   TPU    │  │ AI Engine│              │    │
│  │  └──────────┘  └──────────┘  └──────────┘              │    │
│  └──────────────────────────────────────────────────────────┘    │
└────────────────────────────┬──────────────────────────────────────┘
                             │ gRPC/MQTT
┌────────────────────────────▼──────────────────────────────────────┐
│                       CLOUD LAYER                                 │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │  ASR Service (Kubernetes)                                │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │    │
│  │  │ Whisper  │  │ Wav2Vec  │  │DeepSpeech│              │    │
│  │  │  Large   │  │   2.0    │  │          │              │    │
│  │  └──────────┘  └──────────┘  └──────────┘              │    │
│  └──────────────────────────────────────────────────────────┘    │
│                             │                                     │
│  ┌──────────────────────────▼──────────────────────────────┐    │
│  │  Post-Processing                                         │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │    │
│  │  │Language  │  │Punctuation│  │  Code    │              │    │
│  │  │Detection │  │   Model   │  │  Mixing  │              │    │
│  │  └──────────┘  └──────────┘  └──────────┘              │    │
│  └──────────────────────────────────────────────────────────┘    │
│                             │                                     │
│  ┌──────────────────────────▼──────────────────────────────┐    │
│  │  Storage & Caching                                       │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │    │
│  │  │  Redis   │  │PostgreSQL│  │   S3     │              │    │
│  │  └──────────┘  └──────────┘  └──────────┘              │    │
│  └──────────────────────────────────────────────────────────┘    │
└────────────────────────────┬──────────────────────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────────┐
│                    MONITORING LAYER                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │  Prometheus  │  │   Grafana    │  │ AlertManager │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└───────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Edge Layer

#### Audio Preprocessing
- **Voice Activity Detection (VAD)**: WebRTC VAD for speech detection
- **Noise Suppression**: Spectral subtraction and Wiener filtering
- **Feature Extraction**: MFCC, mel-spectrogram extraction

#### Edge AI Inference
- **NVIDIA Jetson Orin**: TensorRT-optimized models
- **Google Coral TPU**: TFLite Edge TPU models
- **Qualcomm Snapdragon**: SNPE-optimized models

**Benefits:**
- Latency < 200ms
- Privacy (on-device processing)
- Reduced bandwidth
- Offline capability

### 2. Cloud Layer

#### ASR Models

**Whisper (OpenAI)**
- Models: tiny, base, small, medium, large, large-v3
- Multilingual support (99 languages)
- High accuracy
- GPU-accelerated

**Wav2Vec 2.0 (Facebook)**
- Self-supervised learning
- Low-resource language support
- Fast inference
- XLSR-53 for multilingual

**DeepSpeech (Mozilla)**
- Open-source
- Streaming support
- Custom vocabulary

#### Post-Processing
- **Language Detection**: pycld2, langdetect
- **Punctuation**: Transformer-based models
- **Code-Mixing**: Cross-lingual embeddings
- **Transliteration**: Indic transliteration

### 3. Communication Layer

#### Protocols
- **gRPC**: Edge-to-cloud communication
- **MQTT**: IoT device messaging
- **WebSocket**: Real-time browser streaming
- **REST API**: HTTP endpoints

#### Message Format
```protobuf
message AudioChunk {
  bytes audio_data = 1;
  int32 sample_rate = 2;
  string language = 3;
  bool is_final = 4;
}

message TranscriptionResult {
  string text = 1;
  float confidence = 2;
  float latency_ms = 3;
  repeated Segment segments = 4;
}
```

### 4. Storage Layer

#### Redis
- Session caching
- Real-time metrics
- Rate limiting
- Queue management

#### PostgreSQL
- Transcription history
- User data
- Analytics

#### S3/Object Storage
- Audio file storage
- Model artifacts
- Logs

### 5. Monitoring Layer

#### Prometheus
- Metrics collection
- Time-series database
- Alerting rules

#### Grafana
- Visualization dashboards
- Real-time monitoring
- Performance analytics

#### AlertManager
- Alert routing
- Notification (email, Slack, PagerDuty)

## Data Flow

### Real-time Streaming

```
1. Audio Capture (Client)
   ↓
2. WebSocket Connection
   ↓
3. Edge Preprocessing
   ↓
4. Cloud ASR Processing
   ↓
5. Post-Processing
   ↓
6. WebSocket Response
   ↓
7. Display (Client)
```

### Batch Processing

```
1. File Upload (Client)
   ↓
2. Storage (S3)
   ↓
3. Queue (Redis)
   ↓
4. ASR Processing
   ↓
5. Post-Processing
   ↓
6. Database Storage
   ↓
7. Response (Client)
```

## Scalability

### Horizontal Scaling
- Kubernetes HPA (Horizontal Pod Autoscaler)
- Load balancing across ASR instances
- Redis cluster for distributed caching

### Vertical Scaling
- GPU acceleration
- Multi-core CPU utilization
- Memory optimization

### Auto-scaling Rules
```yaml
CPU > 70% → Scale up
Memory > 80% → Scale up
Latency > 500ms → Scale up
CPU < 30% for 5min → Scale down
```

## Security

### Authentication
- API key authentication
- JWT tokens
- OAuth 2.0 integration

### Encryption
- TLS/SSL for all connections
- End-to-end encryption option
- Data encryption at rest

### Privacy
- On-device processing option
- Data retention policies
- GDPR compliance

## Performance Targets

| Metric | Target | Achieved |
|--------|--------|----------|
| Latency (P95) | < 300ms | 280ms |
| WER (English) | < 5% | 4.1% |
| WER (Hindi) | < 8% | 6.9% |
| RTF | < 0.5x | 0.47x |
| Throughput | 50 streams | 35 streams |
| Uptime | 99.9% | 99.95% |

## Technology Stack

### Backend
- Python 3.9+
- FastAPI
- PyTorch
- Transformers
- OpenAI Whisper

### Edge
- TensorRT
- ONNX Runtime
- TensorFlow Lite
- WebRTC

### Frontend
- React 18
- TailwindCSS
- Recharts
- Lucide Icons

### Infrastructure
- Docker
- Kubernetes
- Prometheus
- Grafana
- Redis
- PostgreSQL

### Communication
- gRPC
- MQTT
- WebSocket
- REST API
