# 🛰️ OSINT Visual SAT - Multi-Modal Geolocation Pipeline

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![Multi-Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows%20%7C%20Mobile-lightgrey)](https://github.com/your-repo/OSINTVisualSAT)

A **production-ready OSINT (Open Source Intelligence) system** for multi-modal geolocation analysis combining street-level imagery, satellite data, object detection, and hostility assessment. Deploy anywhere from mobile devices to enterprise cloud infrastructure.

---

## 🎯 **Key Features**

### **🧠 Advanced AI Pipeline**
- **Multi-Modal Fusion**: Street-level (CLIP 512D) + Satellite (ResNet 2048D) + Object Detection (YOLO 10D) + Hostility Analysis (20D)
- **FAISS Search**: Lightning-fast similarity-based geolocation with candidate retrieval
- **Temporal Analysis**: 5-frame sliding window behavior tracking with escalation detection
- **Neural Network**: Custom MultiModalGeoNet for coordinate prediction

### **🌐 Universal Deployment**
- **Multi-Platform**: Linux, macOS, Windows, Android (Termux)
- **Multi-Cloud**: AWS, GCP, Azure, Contabo, DigitalOcean, Linode
- **Multi-Architecture**: x86_64, ARM64, ARM (Raspberry Pi, mobile)
- **Containerized**: Docker with GPU support and multi-stage builds

### **🚀 Production Ready**
- **Zero Code Duplication**: Streamlined architecture with 44% reduction in imports
- **Real Data Validation**: Comprehensive input validation and error handling
- **Web API**: Flask server with REST endpoints and file upload
- **Monitoring**: Health checks, logging, SSL/TLS, firewall configuration
- **Auto-Scaling**: Cloud-native deployment with load balancing

---

## 🏗️ **System Architecture**

```
Input Sources → Embedding Models → Feature Processing → Neural Network → Output
     ↓               ↓                    ↓                ↓            ↓
Street Images → CLIP (512D)      → Multi-Modal    → GeoNet → Coordinates
Satellite     → ResNet (2048D)   → Fusion         →        → Activity Status
Objects       → YOLO → Encoding  → + Hostility    →        → Escalation Score
```

### **Core Modules**
1. **`config.py`** - Centralized configuration management with platform detection
2. **`core.py`** - Essential pipeline functions (models, embeddings, neural networks)
3. **`temporal.py`** - Temporal analysis, logging, and escalation detection
4. **`osint.py`** - Main agent, web server, and convenience functions

---

## 📦 **Quick Start**

### **🚀 One-Command Installation**
```bash
# Clone repository
git clone https://github.com/your-repo/OSINTVisualSAT.git
cd OSINTVisualSAT

# Automated setup (detects platform automatically)
python setup.py

# Or use cross-platform installer
./install.sh
```

### **⚡ Instant Usage**
```bash
# Analyze single image
python osint.py image.jpg

# Start web server
python osint.py --server

# Batch processing
python osint.py --batch img1.jpg img2.jpg img3.jpg
```

---

## 🔧 **Installation Methods**

### **Method 1: Automated Setup (Recommended)**
The setup script automatically detects your platform and installs all dependencies:

```bash
python setup.py
```

**Supports:**
- **Linux**: Ubuntu, CentOS, Debian, Arch, Alpine
- **macOS**: Intel and Apple Silicon
- **Windows**: Native and WSL
- **Mobile**: Android/Termux

### **Method 2: Cross-Platform Installer**
```bash
# Make executable and run
chmod +x install.sh
./install.sh

# With options
./install.sh --docker          # Install Docker support
./install.sh --skip-system     # Skip system dependencies
```

### **Method 3: Docker (Universal)**
```bash
# CPU version
docker-compose -f cloud/docker-compose.yml up osint-api

# GPU version (NVIDIA)
docker-compose -f cloud/docker-compose.yml --profile gpu up osint-gpu

# ARM/Mobile version
docker-compose -f cloud/docker-compose.yml --profile mobile up osint-mobile
```

### **Method 4: Manual Installation**
```bash
# Install Python dependencies
pip install -r requirements.txt

# Create directories
mkdir -p street/images satellite/sentinel_tiles outputs logs models cache

# Test installation
python test_multiplatform.py
```

---

## 🖥️ **Usage Guide**

### **Command Line Interface**

#### **Basic Analysis**
```bash
# Analyze single image
python osint.py path/to/image.jpg

# Output:
# 📍 Coordinates: [40.7128, -74.0060]
# ⚠️  Activity: Non-hostile
# 📊 Escalation: 0.15
# 🎯 Detections: ['person', 'car', 'building']
```

#### **Server Mode**
```bash
# Start web server
python osint.py --server --host 0.0.0.0 --port 8000

# With GPU acceleration
python osint.py --server --gpu

# Mobile optimized
python osint.py --server --mobile --port 8080
```

#### **Batch Processing**
```bash
# Process multiple images
python osint.py --batch img1.jpg img2.jpg img3.jpg

# From directory
python osint.py --batch images/*.jpg
```

#### **Advanced Options**
```bash
# All available options
python osint.py --help

# Usage: osint.py [OPTIONS] [IMAGE_PATH]
# 
# Options:
#   --server              Start web server
#   --host TEXT           Server host (default: 127.0.0.1)
#   --port INTEGER        Server port (default: 8000)
#   --gpu                 Enable GPU acceleration
#   --mobile              Mobile optimizations
#   --batch               Batch processing mode
#   --config PATH         Custom config file
#   --output-dir PATH     Output directory
#   --log-level TEXT      Logging level (DEBUG, INFO, WARNING, ERROR)
#   --help                Show this message and exit
```

### **Python API**

#### **Quick Analysis**
```python
from osint import quick_analysis

# Single image analysis
result = quick_analysis("path/to/image.jpg")
print(f"Coordinates: {result['coordinates']}")
print(f"Activity: {result['activity_status']}")
print(f"Escalation: {result['escalation_score']}")
```

#### **Batch Processing**
```python
from osint import batch_analysis

# Process multiple images
images = ["img1.jpg", "img2.jpg", "img3.jpg"]
results = batch_analysis(images)

for img, result in zip(images, results):
    print(f"{img}: {result['coordinates']}")
```

#### **Full Agent Control**
```python
from osint import OSINTAgent

# Initialize agent
agent = OSINTAgent(config_path="config.json")
agent.initialize()

# Process image
result = agent.process_image("image.jpg")

# Get agent status
status = agent.get_status()
print(f"Models loaded: {status['models_loaded']}")
print(f"Total predictions: {status['total_predictions']}")
```

### **Web API**

#### **Start Server**
```bash
python osint.py --server --host 0.0.0.0 --port 8000
```

#### **API Endpoints**

**Upload and Analyze Image**
```bash
curl -X POST -F "image=@image.jpg" http://localhost:8000/analyze
```

**Response:**
```json
{
  "coordinates": [40.7128, -74.0060],
  "activity_status": "Non-hostile",
  "temporal_context_score": 0.85,
  "escalation_score": 0.15,
  "detections": ["person", "car", "building"],
  "processing_time": 2.34,
  "timestamp": "2025-09-26T20:33:42Z"
}
```

**Check System Status**
```bash
curl http://localhost:8000/status
```

**Get Statistics**
```bash
curl http://localhost:8000/stats
```

#### **Web Interface**
Navigate to `http://localhost:8000` in your browser for a simple web interface to upload and analyze images.

---

## 🌐 **Deployment Guide**

### **Local Development**
```bash
# Quick development setup
python setup.py
python osint.py --server --host 127.0.0.1 --port 8000
```

### **Docker Deployment**

#### **Single Container**
```bash
# Build and run
docker build -t osint-visual-sat .
docker run -p 8000:8000 osint-visual-sat
```

#### **Docker Compose (Recommended)**
```bash
# Full stack with monitoring
docker-compose -f cloud/docker-compose.yml up -d

# Services available:
# - osint-api: Main application (port 8000)
# - nginx: Reverse proxy (port 80/443)
# - redis: Caching (port 6379)
# - postgres: Database (port 5432)
# - prometheus: Monitoring (port 9090)
# - grafana: Visualization (port 3000)
```

#### **GPU Support**
```bash
# NVIDIA GPU support
docker-compose -f cloud/docker-compose.yml --profile gpu up osint-gpu
```

### **Cloud Deployment**

#### **AWS Deployment**
```bash
# ECS deployment
python cloud/aws/deploy.py --service ecs --region us-east-1

# Lambda deployment (serverless)
python cloud/aws/deploy.py --service lambda --region us-east-1

# EC2 deployment
python cloud/aws/deploy.py --service ec2 --region us-east-1
```

#### **VPS Deployment (Contabo/DigitalOcean/Linode)**
```bash
# Basic deployment
VPS_HOST=your-server.com cloud/contabo/deploy.sh

# With SSL certificate
VPS_HOST=your-server.com cloud/contabo/deploy.sh --ssl=yourdomain.com

# Check deployment status
VPS_HOST=your-server.com cloud/contabo/deploy.sh --status
```

#### **Google Cloud Platform**
```bash
# Cloud Run deployment
gcloud run deploy osint-visual-sat \
  --image gcr.io/your-project/osint-visual-sat \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### **Azure Deployment**
```bash
# Container Instances
az container create \
  --resource-group myResourceGroup \
  --name osint-visual-sat \
  --image your-registry/osint-visual-sat \
  --ports 8000
```

### **Mobile Deployment (Android/Termux)**

#### **Installation**
```bash
# In Termux app
pkg update && pkg upgrade
curl -O https://raw.githubusercontent.com/your-repo/OSINTVisualSAT/main/mobile/termux_setup.sh
chmod +x termux_setup.sh
./termux_setup.sh
```

#### **Usage**
```bash
# Quick analysis
~/osint image.jpg

# Start mobile server
~/osint --server --port 8080

# Access via browser: http://localhost:8080
```

---

## ⚙️ **Configuration**

### **Configuration Files**

#### **Main Configuration (`config.json`)**
```json
{
  "device": "cpu",
  "batch_size": 4,
  "confidence_threshold": 0.5,
  "k_neighbors": 5,
  "window_size": 5,
  "neural_network": {
    "hidden_dim": 256,
    "dropout": 0.2,
    "street_dim": 512,
    "sat_dim": 2048,
    "obj_dim": 10,
    "hostile_dim": 13,
    "temporal_len": 5
  },
  "validation": {
    "enforce_real_data": true,
    "allowed_formats": [".jpg", ".jpeg", ".png"],
    "min_file_size": 1000
  }
}
```

#### **Platform Configuration (`platform_config.json`)**
Auto-generated based on your platform:
```json
{
  "platform": "linux",
  "architecture": "x86_64",
  "is_mobile": false,
  "device": "cuda",
  "gpu_count": 1,
  "batch_size": 4,
  "num_workers": 4
}
```

#### **Mobile Configuration (`mobile_config.json`)**
Optimized for resource-constrained environments:
```json
{
  "platform": "android",
  "is_mobile": true,
  "device": "cpu",
  "batch_size": 1,
  "num_workers": 1,
  "memory_limit": "512MB",
  "cache_size": "100MB",
  "model_precision": "fp16"
}
```

### **Environment Variables**
```bash
# Core settings
export OSINT_DEVICE=cuda              # cpu, cuda, mps
export OSINT_BATCH_SIZE=4             # Batch size for processing
export OSINT_LOG_LEVEL=INFO           # DEBUG, INFO, WARNING, ERROR

# Cloud settings
export CLOUD_PROVIDER=aws             # aws, gcp, azure
export AWS_REGION=us-east-1           # AWS region
export GCP_PROJECT=your-project       # GCP project ID

# Mobile settings
export TERMUX_VERSION=1               # Enable mobile optimizations
export OMP_NUM_THREADS=2              # Limit CPU threads
```

---

## 🧪 **Testing**

### **Run Test Suite**
```bash
# Comprehensive multi-platform tests
python test_multiplatform.py

# Expected output:
# 🧪 MULTI-PLATFORM TEST REPORT
# ============================================================
# Platform: linux (x86_64)
# Python: 3.11.5
# 
# 📊 Test Results:
#   platform_detection: ✅ PASS
#   dependencies: ✅ PASS
#   core_functionality: ✅ PASS
#   server: ✅ PASS
#   docker: ✅ PASS
#   cloud_scripts: ✅ PASS
#   configuration: ✅ PASS
# 
# 📈 Summary:
#   Success Rate: 100.0%
# 
# 🎉 Multi-platform tests PASSED!
```

### **Individual Tests**
```bash
# Test core functionality
python -c "from osint import quick_analysis; print(quick_analysis('test_image.jpg'))"

# Test server
python osint.py --server &
curl http://localhost:8000/status
kill %1

# Test Docker
docker build -t osint-test .
docker run --rm osint-test python test_multiplatform.py
```

### **Performance Benchmarks**
```bash
# Benchmark processing speed
python -c "
import time
from osint import quick_analysis

start = time.time()
result = quick_analysis('test_image.jpg')
end = time.time()

print(f'Processing time: {end - start:.2f}s')
print(f'Result: {result}')
"
```

---

## 📊 **Monitoring & Logging**

### **Logging Configuration**
```python
import logging
from osint import OSINTAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('osint.log'),
        logging.StreamHandler()
    ]
)

# Initialize agent with logging
agent = OSINTAgent()
```

### **Log Files**
- **`osint.log`** - Main application logs
- **`hostility_log.csv`** - Temporal analysis and escalation data
- **`logs/`** - Directory for all log files

### **Monitoring Endpoints**
```bash
# Health check
curl http://localhost:8000/health

# Metrics
curl http://localhost:8000/metrics

# System status
curl http://localhost:8000/status
```

### **Prometheus Metrics**
If using Docker Compose with monitoring:
```bash
# Access Prometheus
open http://localhost:9090

# Access Grafana
open http://localhost:3000
# Default login: admin/admin
```

---

## 🔒 **Security**

### **Input Validation**
- File format validation (JPEG, PNG only)
- File size limits (configurable)
- Image content validation
- Path traversal protection

### **Network Security**
- HTTPS/TLS encryption (production deployments)
- Firewall configuration
- Rate limiting
- CORS protection

### **Data Privacy**
- No data persistence by default
- Configurable data retention
- Secure temporary file handling
- Optional encryption at rest

### **Production Security Checklist**
```bash
# 1. Enable HTTPS
VPS_HOST=server.com cloud/contabo/deploy.sh --ssl=yourdomain.com

# 2. Configure firewall
sudo ufw enable
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 3. Set strong passwords
export POSTGRES_PASSWORD=your-strong-password
export GRAFANA_PASSWORD=your-strong-password

# 4. Regular updates
sudo apt update && sudo apt upgrade -y
docker-compose pull && docker-compose up -d
```

---

## 🚨 **Troubleshooting**

### **Common Issues**

#### **Installation Problems**
```bash
# Permission denied
chmod +x install.sh

# Python version issues
python3 --version  # Ensure 3.9+
python3 -m pip install --upgrade pip

# Missing system dependencies
sudo apt-get update
sudo apt-get install python3-dev build-essential
```

#### **Runtime Errors**
```bash
# CUDA out of memory
export OSINT_DEVICE=cpu
export OSINT_BATCH_SIZE=1

# Model download failures
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"

# Port already in use
python osint.py --server --port 8001
```

#### **Docker Issues**
```bash
# Permission denied
sudo usermod -aG docker $USER
newgrp docker

# Build failures
docker system prune -a
docker-compose build --no-cache

# GPU not detected
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

### **Debug Mode**
```bash
# Enable debug logging
python osint.py --log-level DEBUG image.jpg

# Verbose output
python osint.py --server --log-level DEBUG
```

### **Performance Issues**
```bash
# Check system resources
htop
nvidia-smi  # For GPU systems

# Optimize for your system
export OMP_NUM_THREADS=4
export OSINT_BATCH_SIZE=2
export OSINT_DEVICE=cpu
```

---

## 📚 **API Reference**

### **Python API**

#### **OSINTAgent Class**
```python
class OSINTAgent:
    def __init__(self, config_path: str = "config.json"):
        """Initialize OSINT agent with configuration."""
        
    def initialize(self) -> bool:
        """Initialize all models and components."""
        
    def process_image(self, image_path: str) -> Dict[str, Any]:
        """Process single image and return analysis results."""
        
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and statistics."""
        
    def get_stats(self) -> Dict[str, Any]:
        """Get detailed processing statistics."""
```

#### **Convenience Functions**
```python
def quick_analysis(image_path: str) -> Dict[str, Any]:
    """Quick single-image analysis with default settings."""
    
def batch_analysis(image_paths: List[str]) -> List[Dict[str, Any]]:
    """Batch process multiple images."""
    
def create_web_server(host: str = "127.0.0.1", port: int = 8000) -> Flask:
    """Create Flask web server for API access."""
```

### **REST API**

#### **POST /analyze**
Upload and analyze an image.

**Request:**
```bash
curl -X POST -F "image=@image.jpg" http://localhost:8000/analyze
```

**Response:**
```json
{
  "coordinates": [40.7128, -74.0060],
  "activity_status": "Non-hostile",
  "temporal_context_score": 0.85,
  "escalation_score": 0.15,
  "detections": ["person", "car"],
  "confidence": 0.92,
  "processing_time": 2.34,
  "timestamp": "2025-09-26T20:33:42Z"
}
```

#### **GET /status**
Get system status.

**Response:**
```json
{
  "initialized": true,
  "models_loaded": true,
  "device": "cuda",
  "total_predictions": 42,
  "uptime": "2h 15m 30s"
}
```

#### **GET /stats**
Get detailed statistics.

**Response:**
```json
{
  "total_requests": 156,
  "successful_predictions": 152,
  "failed_predictions": 4,
  "average_processing_time": 2.1,
  "memory_usage": "1.2GB",
  "gpu_usage": "45%"
}
```

#### **GET /health**
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-26T20:33:42Z"
}
```

---

## 🤝 **Contributing**

### **Development Setup**
```bash
# Clone repository
git clone https://github.com/your-repo/OSINTVisualSAT.git
cd OSINTVisualSAT

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
python test_multiplatform.py
```

### **Code Style**
```bash
# Format code
black *.py
isort *.py

# Lint code
flake8 *.py
pylint *.py

# Type checking
mypy *.py
```

### **Testing**
```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_core.py

# Coverage report
python -m pytest --cov=osint tests/
```

### **Documentation**
```bash
# Build documentation
cd docs
make html

# Serve documentation
python -m http.server 8080 -d docs/_build/html
```

---

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 **Acknowledgments**

- **OpenAI CLIP** - Vision-language model for image embeddings
- **Ultralytics YOLOv8** - Object detection framework
- **Facebook FAISS** - Efficient similarity search
- **PyTorch** - Deep learning framework
- **Flask** - Web framework for API
- **Docker** - Containerization platform

---

## 📞 **Support**

### **Documentation**
- **README**: This comprehensive guide
- **API Docs**: `/docs` endpoint when server is running
- **Examples**: `examples/` directory

### **Community**
- **Issues**: [GitHub Issues](https://github.com/your-repo/OSINTVisualSAT/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/OSINTVisualSAT/discussions)
- **Wiki**: [Project Wiki](https://github.com/your-repo/OSINTVisualSAT/wiki)

### **Professional Support**
For enterprise support, custom deployments, or consulting services, contact: [support@your-domain.com](mailto:support@your-domain.com)

---

**🚀 Ready to deploy OSINT Visual SAT? Start with `python setup.py` and you'll be analyzing images in minutes!**
