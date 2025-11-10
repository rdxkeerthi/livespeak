# LiveSpeak Deployment Guide

Complete guide for deploying LiveSpeak in various environments.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Kubernetes Deployment](#kubernetes-deployment)
4. [Cloud Platforms](#cloud-platforms)
5. [Edge Devices](#edge-devices)
6. [Production Considerations](#production-considerations)

---

## Local Development

### Prerequisites

- Python 3.9+
- Node.js 18+
- 8GB RAM minimum
- 20GB disk space

### Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Download models
python scripts/download_models.py

# Configure environment
cp .env.example .env

# Start backend
python src/cloud/asr_service.py

# Start web interface (separate terminal)
cd web
npm install
npm run dev
```

### Access

- API: http://localhost:8000
- Web: http://localhost:3000
- Docs: http://localhost:8000/docs

---

## Docker Deployment

### Single Container

```bash
# Build image
docker build -t livespeak:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -p 8001:8001 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/data:/app/data \
  --name livespeak \
  livespeak:latest
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### GPU Support

```bash
# Start with GPU
docker-compose --profile gpu up -d

# Verify GPU access
docker exec livespeak-asr-gpu nvidia-smi
```

### Services

| Service | Port | Description |
|---------|------|-------------|
| ASR Service | 8000 | Main API |
| WebSocket | 8001 | Streaming |
| Redis | 6379 | Caching |
| Prometheus | 9090 | Metrics |
| Grafana | 3001 | Dashboard |
| Web UI | 3000 | Interface |

---

## Kubernetes Deployment

### Prerequisites

- Kubernetes 1.20+
- kubectl configured
- 3+ nodes recommended
- GPU nodes (optional)

### Deploy

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Create persistent volumes
kubectl apply -f k8s/pvc.yaml

# Create config maps
kubectl apply -f k8s/configmap.yaml

# Deploy services
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Enable autoscaling
kubectl apply -f k8s/hpa.yaml

# Verify deployment
kubectl get pods -n livespeak
kubectl get svc -n livespeak
```

### Access Services

```bash
# Get service URLs
kubectl get svc -n livespeak

# Port forward for local access
kubectl port-forward -n livespeak svc/livespeak-asr 8000:8000
kubectl port-forward -n livespeak svc/livespeak-grafana 3001:3001
```

### Scaling

```bash
# Manual scaling
kubectl scale deployment livespeak-asr -n livespeak --replicas=5

# Check HPA status
kubectl get hpa -n livespeak

# View autoscaling events
kubectl describe hpa livespeak-asr-hpa -n livespeak
```

### Monitoring

```bash
# View logs
kubectl logs -f -n livespeak deployment/livespeak-asr

# Check metrics
kubectl top pods -n livespeak
kubectl top nodes

# Access Grafana
kubectl port-forward -n livespeak svc/livespeak-grafana 3001:3000
# Open http://localhost:3001 (admin/admin)
```

---

## Cloud Platforms

### AWS

#### EKS Deployment

```bash
# Create EKS cluster
eksctl create cluster \
  --name livespeak-cluster \
  --region us-west-2 \
  --nodegroup-name standard-workers \
  --node-type t3.xlarge \
  --nodes 3 \
  --nodes-min 2 \
  --nodes-max 5

# Configure kubectl
aws eks update-kubeconfig --name livespeak-cluster --region us-west-2

# Deploy LiveSpeak
kubectl apply -f k8s/
```

#### GPU Nodes

```bash
# Add GPU node group
eksctl create nodegroup \
  --cluster livespeak-cluster \
  --name gpu-workers \
  --node-type p3.2xlarge \
  --nodes 1 \
  --nodes-min 1 \
  --nodes-max 3 \
  --node-labels gpu=true

# Install NVIDIA device plugin
kubectl apply -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/main/nvidia-device-plugin.yml
```

#### Load Balancer

```bash
# Install AWS Load Balancer Controller
kubectl apply -k "github.com/aws/eks-charts/stable/aws-load-balancer-controller//crds?ref=master"

# Update service to use ALB
kubectl annotate service livespeak-asr -n livespeak \
  service.beta.kubernetes.io/aws-load-balancer-type=nlb
```

### Google Cloud (GKE)

```bash
# Create GKE cluster
gcloud container clusters create livespeak-cluster \
  --zone us-central1-a \
  --num-nodes 3 \
  --machine-type n1-standard-4 \
  --enable-autoscaling \
  --min-nodes 2 \
  --max-nodes 5

# Get credentials
gcloud container clusters get-credentials livespeak-cluster --zone us-central1-a

# Deploy
kubectl apply -f k8s/
```

### Azure (AKS)

```bash
# Create AKS cluster
az aks create \
  --resource-group livespeak-rg \
  --name livespeak-cluster \
  --node-count 3 \
  --node-vm-size Standard_D4s_v3 \
  --enable-cluster-autoscaler \
  --min-count 2 \
  --max-count 5

# Get credentials
az aks get-credentials --resource-group livespeak-rg --name livespeak-cluster

# Deploy
kubectl apply -f k8s/
```

---

## Edge Devices

### NVIDIA Jetson

```bash
# Install JetPack SDK
sudo apt update
sudo apt install nvidia-jetpack

# Install Python dependencies
pip3 install -r requirements.txt

# Download edge models
python3 scripts/download_models.py --edge jetson

# Run edge processor
python3 -m src.edge.edge_processor --device jetson
```

### Google Coral

```bash
# Install Edge TPU runtime
echo "deb https://packages.cloud.google.com/apt coral-edgetpu-stable main" | sudo tee /etc/apt/sources.list.d/coral-edgetpu.list
curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo apt-key add -
sudo apt update
sudo apt install libedgetpu1-std python3-pycoral

# Run edge processor
python3 -m src.edge.edge_processor --device coral
```

### Raspberry Pi

```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip portaudio19-dev

# Install Python packages
pip3 install -r requirements.txt

# Run CPU-only mode
python3 -m src.edge.edge_processor --device cpu
```

---

## Production Considerations

### Security

1. **Enable Authentication**
   ```bash
   # Set in .env
   API_KEY_REQUIRED=true
   API_KEY=your-secure-api-key
   SECRET_KEY=your-secret-key
   ```

2. **Use HTTPS**
   ```bash
   # Install cert-manager
   kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
   
   # Create certificate
   kubectl apply -f k8s/certificate.yaml
   ```

3. **Network Policies**
   ```bash
   kubectl apply -f k8s/network-policy.yaml
   ```

### High Availability

1. **Multiple Replicas**
   ```yaml
   replicas: 3  # Minimum for HA
   ```

2. **Pod Disruption Budget**
   ```yaml
   apiVersion: policy/v1
   kind: PodDisruptionBudget
   metadata:
     name: livespeak-pdb
   spec:
     minAvailable: 2
     selector:
       matchLabels:
         app: livespeak
   ```

3. **Health Checks**
   ```yaml
   livenessProbe:
     httpGet:
       path: /health
       port: 8000
     initialDelaySeconds: 30
     periodSeconds: 10
   ```

### Performance Optimization

1. **Resource Limits**
   ```yaml
   resources:
     requests:
       memory: "2Gi"
       cpu: "1000m"
     limits:
       memory: "8Gi"
       cpu: "4000m"
   ```

2. **Model Caching**
   ```bash
   # Use persistent volume for models
   # Pre-download models to avoid cold starts
   ```

3. **Connection Pooling**
   ```python
   # Configure in .env
   MAX_CONCURRENT_STREAMS=50
   WORKERS=4
   ```

### Monitoring

1. **Prometheus Alerts**
   ```yaml
   # Configure in monitoring/alerts.yml
   - alert: HighLatency
     expr: asr_latency_ms > 500
   ```

2. **Grafana Dashboards**
   ```bash
   # Import dashboard
   kubectl apply -f monitoring/grafana-dashboard.json
   ```

3. **Logging**
   ```bash
   # Use ELK stack or cloud logging
   LOG_LEVEL=INFO
   ```

### Backup

1. **Database Backup**
   ```bash
   # Backup PostgreSQL
   kubectl exec -n livespeak postgres-0 -- pg_dump -U postgres livespeak > backup.sql
   ```

2. **Model Backup**
   ```bash
   # Backup models to S3
   aws s3 sync models/ s3://livespeak-models/
   ```

### Disaster Recovery

1. **Multi-region Deployment**
2. **Regular Backups**
3. **Failover Strategy**
4. **Documentation**

---

## Troubleshooting

### Common Issues

**Issue: High Latency**
```bash
# Check resource usage
kubectl top pods -n livespeak

# Scale up
kubectl scale deployment livespeak-asr -n livespeak --replicas=5

# Enable GPU
docker-compose --profile gpu up -d
```

**Issue: Out of Memory**
```bash
# Increase memory limits
# Edit k8s/deployment.yaml
resources:
  limits:
    memory: "16Gi"

# Use smaller model
DEFAULT_MODEL=whisper-small
```

**Issue: Connection Refused**
```bash
# Check service status
kubectl get svc -n livespeak

# Check firewall rules
# Verify port forwarding
```

---

## Support

- Documentation: https://docs.livespeak.ai
- Issues: https://github.com/yourusername/livespeak/issues
- Email: support@livespeak.ai
