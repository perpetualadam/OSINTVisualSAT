# 🔧 OSINT Visual SAT - Troubleshooting Guide

Complete troubleshooting guide for common issues and their solutions.

---

## 🚨 **Quick Diagnostics**

### **Run System Check**
```bash
# Comprehensive system test
python test_multiplatform.py

# Quick health check
python -c "from osint import quick_analysis; print('✅ System OK')"

# Check dependencies
python -c "import torch, cv2, transformers, ultralytics, faiss; print('✅ All dependencies OK')"
```

### **Check System Resources**
```bash
# Memory usage
free -h

# Disk space
df -h

# CPU usage
htop

# GPU status (if available)
nvidia-smi
```

---

## 🐛 **Installation Issues**

### **Python Version Problems**

#### **Problem**: "Python version not supported"
```bash
python --version  # Shows Python 2.x or < 3.9
```

**Solution:**
```bash
# Install Python 3.9+
# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-pip python3.11-venv

# macOS
brew install python@3.11

# Windows
# Download from python.org

# Update alternatives
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
```

### **Permission Denied Errors**

#### **Problem**: "Permission denied" during installation
```bash
./install.sh
# bash: ./install.sh: Permission denied
```

**Solution:**
```bash
# Make script executable
chmod +x install.sh
chmod +x cloud/contabo/deploy.sh
chmod +x mobile/termux_setup.sh

# Or run with bash
bash install.sh
```

#### **Problem**: "Permission denied" for pip install
```bash
pip install -r requirements.txt
# ERROR: Could not install packages due to an EnvironmentError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Use user installation
pip install --user -r requirements.txt

# Or create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### **Package Installation Failures**

#### **Problem**: "Failed building wheel for [package]"
```bash
# Building wheel for package failed
```

**Solution:**
```bash
# Install build dependencies
# Ubuntu/Debian
sudo apt install python3-dev build-essential libffi-dev libssl-dev

# CentOS/RHEL
sudo yum install python3-devel gcc gcc-c++ openssl-devel libffi-devel

# macOS
xcode-select --install

# Upgrade pip and setuptools
pip install --upgrade pip setuptools wheel
```

#### **Problem**: PyTorch installation fails
```bash
# Could not find a version that satisfies the requirement torch
```

**Solution:**
```bash
# Install PyTorch with specific index
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# For CUDA (check your CUDA version first)
nvidia-smi  # Check CUDA version
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### **Model Download Issues**

#### **Problem**: "Connection timeout" during model download
```bash
# requests.exceptions.ConnectTimeout: HTTPSConnectionPool
```

**Solution:**
```bash
# Clear cache and retry
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch

# Set proxy if needed
export HTTP_PROXY=http://proxy.company.com:8080
export HTTPS_PROXY=http://proxy.company.com:8080

# Manual download
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
python -c "from transformers import CLIPModel; CLIPModel.from_pretrained('openai/clip-vit-base-patch32')"
```

#### **Problem**: "Disk space" during model download
```bash
# OSError: [Errno 28] No space left on device
```

**Solution:**
```bash
# Check disk space
df -h

# Clean up cache
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch
rm -rf ~/.cache/pip

# Move cache to different location
export HF_HOME=/path/to/larger/disk/huggingface
export TORCH_HOME=/path/to/larger/disk/torch
```

---

## 🏃 **Runtime Issues**

### **Memory Problems**

#### **Problem**: "CUDA out of memory"
```bash
# RuntimeError: CUDA out of memory
```

**Solution:**
```bash
# Switch to CPU
export OSINT_DEVICE=cpu
python osint.py --server

# Reduce batch size
export OSINT_BATCH_SIZE=1

# Clear GPU cache
python -c "import torch; torch.cuda.empty_cache()"

# Check GPU memory
nvidia-smi
```

#### **Problem**: "Out of memory" on CPU
```bash
# MemoryError or system becomes unresponsive
```

**Solution:**
```bash
# Reduce batch size
export OSINT_BATCH_SIZE=1

# Limit number of workers
export OSINT_NUM_WORKERS=1

# Enable swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Add to /etc/fstab for persistence
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### **Performance Issues**

#### **Problem**: Very slow processing
```bash
# Processing takes > 30 seconds per image
```

**Solution:**
```bash
# Check if using GPU
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# Enable GPU if available
export OSINT_DEVICE=cuda
python osint.py --server --gpu

# Optimize CPU usage
export OMP_NUM_THREADS=$(nproc)
export MKL_NUM_THREADS=$(nproc)

# Check system resources
htop
iotop
```

#### **Problem**: High CPU usage
```bash
# CPU usage constantly at 100%
```

**Solution:**
```bash
# Limit CPU threads
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4

# Reduce batch size
export OSINT_BATCH_SIZE=2

# Check for runaway processes
ps aux | grep python
```

### **Model Loading Issues**

#### **Problem**: "Model not found" errors
```bash
# FileNotFoundError: [Errno 2] No such file or directory: 'models/...'
```

**Solution:**
```bash
# Create model directories
mkdir -p models cache

# Re-download models
python -c "
from ultralytics import YOLO
from transformers import CLIPModel
YOLO('yolov8n.pt')
CLIPModel.from_pretrained('openai/clip-vit-base-patch32')
"

# Check model paths
ls -la models/
```

#### **Problem**: "Corrupted model" errors
```bash
# RuntimeError: PytorchStreamReader failed reading zip archive
```

**Solution:**
```bash
# Clear model cache
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch
rm -rf models/*

# Re-download models
python setup.py
```

---

## 🌐 **Server Issues**

### **Port and Network Problems**

#### **Problem**: "Port already in use"
```bash
# OSError: [Errno 98] Address already in use
```

**Solution:**
```bash
# Find process using port
sudo lsof -i :8000
sudo netstat -tulpn | grep :8000

# Kill process
sudo kill -9 <PID>

# Use different port
python osint.py --server --port 8001

# Or find available port
python -c "import socket; s=socket.socket(); s.bind(('',0)); print(s.getsockname()[1]); s.close()"
```

#### **Problem**: "Connection refused" from clients
```bash
# curl: (7) Failed to connect to localhost port 8000: Connection refused
```

**Solution:**
```bash
# Check if server is running
ps aux | grep "osint.py"

# Check server logs
tail -f logs/osint.log

# Start server with correct host
python osint.py --server --host 0.0.0.0 --port 8000

# Check firewall
sudo ufw status
sudo iptables -L
```

#### **Problem**: "Timeout" errors
```bash
# requests.exceptions.ReadTimeout
```

**Solution:**
```bash
# Increase timeout in client
curl --max-time 300 -X POST -F "image=@image.jpg" http://localhost:8000/analyze

# Optimize server performance
export OSINT_DEVICE=cuda
export OSINT_BATCH_SIZE=4

# Check server resources
htop
nvidia-smi
```

### **API Response Issues**

#### **Problem**: "Internal Server Error" (500)
```bash
# {"error": "Internal server error"}
```

**Solution:**
```bash
# Check server logs
tail -f logs/osint.log

# Enable debug mode
python osint.py --server --debug --log-level DEBUG

# Test with simple request
curl http://localhost:8000/health
curl http://localhost:8000/status
```

#### **Problem**: "File too large" (413)
```bash
# {"error": "File too large"}
```

**Solution:**
```bash
# Check file size
ls -lh image.jpg

# Compress image
convert image.jpg -quality 85 -resize 1920x1080 compressed.jpg

# Increase server limit
export OSINT_MAX_FILE_SIZE=100MB
python osint.py --server
```

---

## 🐳 **Docker Issues**

### **Container Problems**

#### **Problem**: "Permission denied" in Docker
```bash
# docker: Got permission denied while trying to connect to the Docker daemon socket
```

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Or use sudo
sudo docker build -t osint-visual-sat .
```

#### **Problem**: Docker build fails
```bash
# ERROR: failed to solve: process "/bin/sh -c pip install -r requirements.txt" did not complete successfully
```

**Solution:**
```bash
# Clear Docker cache
docker system prune -a

# Build with no cache
docker build --no-cache -t osint-visual-sat .

# Check Dockerfile syntax
docker build --dry-run -t osint-visual-sat .
```

#### **Problem**: Container exits immediately
```bash
# docker ps shows container as "Exited (1)"
```

**Solution:**
```bash
# Check container logs
docker logs <container-id>

# Run interactively
docker run -it osint-visual-sat /bin/bash

# Check entry point
docker inspect osint-visual-sat | grep -A 5 "Entrypoint"
```

### **GPU Docker Issues**

#### **Problem**: "NVIDIA-SMI has failed" in container
```bash
# nvidia-smi: command not found
```

**Solution:**
```bash
# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker

# Test GPU access
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

#### **Problem**: "No CUDA-capable device" in container
```bash
# RuntimeError: No CUDA-capable device is detected
```

**Solution:**
```bash
# Run with GPU support
docker run --gpus all -p 8000:8000 osint-visual-sat

# Check GPU availability on host
nvidia-smi

# Use CPU version if no GPU
docker run -e OSINT_DEVICE=cpu -p 8000:8000 osint-visual-sat
```

---

## 📱 **Mobile/Termux Issues**

### **Termux-Specific Problems**

#### **Problem**: "Package not found" in Termux
```bash
# pkg: command not found or package not available
```

**Solution:**
```bash
# Update package lists
pkg update && pkg upgrade

# Install from different repository
pkg install -y python python-pip git

# Manual installation
curl -O https://bootstrap.pypa.io/get-pip.py
python get-pip.py
```

#### **Problem**: "Compilation failed" in Termux
```bash
# error: Microsoft Visual C++ 14.0 is required (on Android!)
```

**Solution:**
```bash
# Install pre-compiled packages
pkg install python-numpy python-scipy

# Use CPU-only PyTorch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Install from wheel
pip install --only-binary=all -r requirements.txt
```

#### **Problem**: "Storage permission denied"
```bash
# PermissionError: [Errno 13] Permission denied: '/storage/emulated/0'
```

**Solution:**
```bash
# Setup storage access
termux-setup-storage

# Check permissions
ls -la ~/storage/

# Use internal storage
mkdir -p ~/osint-data
export OSINT_DATA_DIR=~/osint-data
```

### **Mobile Performance Issues**

#### **Problem**: "Out of memory" on mobile
```bash
# Process killed due to memory pressure
```

**Solution:**
```bash
# Use mobile configuration
cp mobile_config.json config.json

# Reduce batch size
export OSINT_BATCH_SIZE=1
export OSINT_NUM_WORKERS=1

# Limit memory usage
export OSINT_MEMORY_LIMIT=512MB

# Use lightweight models
export OSINT_USE_LIGHTWEIGHT=true
```

---

## ☁️ **Cloud Deployment Issues**

### **AWS Issues**

#### **Problem**: "Access denied" during AWS deployment
```bash
# botocore.exceptions.NoCredentialsError: Unable to locate credentials
```

**Solution:**
```bash
# Configure AWS credentials
aws configure
# or
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret
export AWS_DEFAULT_REGION=us-east-1

# Check credentials
aws sts get-caller-identity
```

#### **Problem**: "Service limit exceeded"
```bash
# LimitExceededException: Cannot exceed quota for PutMetricData
```

**Solution:**
```bash
# Request limit increase
aws support create-case --service-code "service-quotas"

# Use different region
python cloud/aws/deploy.py --service ecs --region us-west-2

# Scale down existing resources
aws ecs update-service --cluster osint-cluster --service osint-service --desired-count 1
```

### **VPS Issues**

#### **Problem**: "Connection timeout" to VPS
```bash
# ssh: connect to host your-server.com port 22: Connection timed out
```

**Solution:**
```bash
# Check VPS status in provider panel
# Verify IP address and SSH key

# Try different port
ssh -p 2222 root@your-server.com

# Check firewall
# In VPS provider panel, ensure SSH (port 22) is allowed
```

#### **Problem**: "Deployment script fails"
```bash
# cloud/contabo/deploy.sh: line 45: docker: command not found
```

**Solution:**
```bash
# Run with setup
VPS_HOST=your-server.com cloud/contabo/deploy.sh

# Manual Docker installation
ssh root@your-server.com
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

---

## 🔍 **Debugging Tools**

### **Enable Debug Mode**
```bash
# Python debugging
python osint.py --server --debug --log-level DEBUG

# Environment variable
export OSINT_DEBUG=true
export OSINT_LOG_LEVEL=DEBUG
```

### **Logging Configuration**
```bash
# Check log files
tail -f logs/osint.log
tail -f logs/hostility_log.csv

# System logs
journalctl -u osint -f

# Docker logs
docker logs -f osint-container
```

### **Performance Profiling**
```bash
# CPU profiling
python -m cProfile -o profile.stats osint.py image.jpg

# Memory profiling
pip install memory-profiler
python -m memory_profiler osint.py image.jpg

# GPU profiling
nvidia-smi -l 1
```

### **Network Debugging**
```bash
# Test connectivity
curl -v http://localhost:8000/health

# Check ports
netstat -tulpn | grep :8000
ss -tulpn | grep :8000

# Test with different tools
wget -O- http://localhost:8000/status
telnet localhost 8000
```

---

## 📞 **Getting Help**

### **Before Asking for Help**

1. **Run diagnostics:**
   ```bash
   python test_multiplatform.py
   ```

2. **Check logs:**
   ```bash
   tail -f logs/osint.log
   ```

3. **Verify system requirements:**
   ```bash
   python --version  # 3.9+
   free -h           # 4GB+ RAM
   df -h             # 10GB+ free space
   ```

4. **Test with minimal example:**
   ```bash
   python -c "from osint import quick_analysis; print('OK')"
   ```

### **Information to Include**

When reporting issues, please include:

- **System information:**
  ```bash
  uname -a
  python --version
  pip list | grep -E "(torch|opencv|transformers|ultralytics|faiss)"
  ```

- **Error messages:** Full error traceback
- **Configuration:** Your config.json file
- **Steps to reproduce:** Exact commands used
- **Expected vs actual behavior**

### **Support Channels**

1. **Documentation:** Check README.md and docs/
2. **GitHub Issues:** [Report bugs](https://github.com/your-repo/OSINTVisualSAT/issues)
3. **Discussions:** [Ask questions](https://github.com/your-repo/OSINTVisualSAT/discussions)
4. **Wiki:** [Community solutions](https://github.com/your-repo/OSINTVisualSAT/wiki)

---

## 🔧 **Common Solutions Summary**

### **Quick Fixes**
```bash
# Clear all caches
rm -rf ~/.cache/huggingface ~/.cache/torch ~/.cache/pip

# Reset to CPU mode
export OSINT_DEVICE=cpu

# Reduce resource usage
export OSINT_BATCH_SIZE=1
export OMP_NUM_THREADS=2

# Restart with clean state
pkill -f osint.py
python osint.py --server
```

### **Emergency Recovery**
```bash
# Complete reinstall
rm -rf venv/
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python setup.py
```

### **Performance Emergency**
```bash
# Minimal resource mode
export OSINT_DEVICE=cpu
export OSINT_BATCH_SIZE=1
export OSINT_NUM_WORKERS=1
export OMP_NUM_THREADS=1
python osint.py --server --port 8000
```

---

**🚀 Most issues can be resolved by following this guide. If you're still stuck, don't hesitate to ask for help in our GitHub discussions!**
