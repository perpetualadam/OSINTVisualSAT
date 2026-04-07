# 🚀 OSINT Visual SAT - Complete Deployment Guide

This guide provides detailed instructions for deploying OSINT Visual SAT across different platforms and environments.

---

## 📋 **Pre-Deployment Checklist**

### **System Requirements**
- **Python**: 3.9+ (3.11+ recommended)
- **Memory**: 4GB RAM minimum, 8GB+ recommended
- **Storage**: 10GB free space for models and cache
- **Network**: Internet connection for model downloads

### **Optional Requirements**
- **GPU**: NVIDIA GPU with CUDA 11.0+ for acceleration
- **Docker**: For containerized deployments
- **Domain**: For SSL/TLS in production deployments

---

## 🖥️ **Local Development Deployment**

### **Quick Start**
```bash
# Clone and setup
git clone https://github.com/your-repo/OSINTVisualSAT.git
cd OSINTVisualSAT
python setup.py

# Test installation
python test_multiplatform.py

# Start development server
python osint.py --server --host 127.0.0.1 --port 8000
```

### **Development with Hot Reload**
```bash
# Install development dependencies
pip install watchdog flask-cors

# Start with auto-reload
python osint.py --server --debug --host 0.0.0.0 --port 8000
```

### **IDE Integration**
```bash
# VS Code configuration (.vscode/launch.json)
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "OSINT Server",
            "type": "python",
            "request": "launch",
            "program": "osint.py",
            "args": ["--server", "--debug"],
            "console": "integratedTerminal"
        }
    ]
}
```

---

## 🐳 **Docker Deployment**

### **Single Container Deployment**
```bash
# Build image
docker build -t osint-visual-sat .

# Run container
docker run -d \
  --name osint-server \
  -p 8000:8000 \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/logs:/app/logs \
  osint-visual-sat

# Check logs
docker logs osint-server

# Stop container
docker stop osint-server
```

### **GPU-Enabled Container**
```bash
# Build GPU image
docker build -t osint-visual-sat:gpu --target gpu .

# Run with GPU support
docker run -d \
  --name osint-gpu \
  --gpus all \
  -p 8000:8000 \
  -v $(pwd)/outputs:/app/outputs \
  osint-visual-sat:gpu
```

### **Docker Compose Deployment**
```bash
# Start full stack
docker-compose -f cloud/docker-compose.yml up -d

# Services started:
# - osint-api (port 8000)
# - nginx (port 80/443)
# - redis (port 6379)
# - postgres (port 5432)
# - prometheus (port 9090)
# - grafana (port 3000)

# Check status
docker-compose -f cloud/docker-compose.yml ps

# View logs
docker-compose -f cloud/docker-compose.yml logs osint-api

# Scale service
docker-compose -f cloud/docker-compose.yml up -d --scale osint-api=3

# Stop all services
docker-compose -f cloud/docker-compose.yml down
```

### **Docker Swarm Deployment**
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c cloud/docker-compose.yml osint-stack

# Check services
docker service ls

# Scale service
docker service scale osint-stack_osint-api=3

# Remove stack
docker stack rm osint-stack
```

---

## ☁️ **Cloud Platform Deployments**

### **AWS Deployment**

#### **ECS (Elastic Container Service)**
```bash
# Deploy to ECS
python cloud/aws/deploy.py --service ecs --region us-east-1

# Custom configuration
python cloud/aws/deploy.py \
  --service ecs \
  --region us-west-2 \
  --cluster-name production-osint \
  --instance-type t3.large
```

#### **Lambda (Serverless)**
```bash
# Deploy to Lambda
python cloud/aws/deploy.py --service lambda --region us-east-1

# With custom memory
python cloud/aws/deploy.py \
  --service lambda \
  --region us-east-1 \
  --memory 1024 \
  --timeout 300
```

#### **EC2 (Virtual Machines)**
```bash
# Deploy to EC2
python cloud/aws/deploy.py --service ec2 --region us-east-1

# With specific instance type
python cloud/aws/deploy.py \
  --service ec2 \
  --region us-east-1 \
  --instance-type t3.xlarge \
  --key-name your-key-pair
```

#### **Manual AWS Setup**
```bash
# 1. Create ECR repository
aws ecr create-repository --repository-name osint-visual-sat

# 2. Build and push image
$(aws ecr get-login --no-include-email)
docker build -t osint-visual-sat .
docker tag osint-visual-sat:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/osint-visual-sat:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/osint-visual-sat:latest

# 3. Create ECS cluster
aws ecs create-cluster --cluster-name osint-cluster

# 4. Register task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# 5. Create service
aws ecs create-service \
  --cluster osint-cluster \
  --service-name osint-service \
  --task-definition osint-task:1 \
  --desired-count 2
```

### **Google Cloud Platform**

#### **Cloud Run (Serverless)**
```bash
# Build and deploy
gcloud builds submit --tag gcr.io/your-project/osint-visual-sat
gcloud run deploy osint-visual-sat \
  --image gcr.io/your-project/osint-visual-sat \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --max-instances 10
```

#### **Google Kubernetes Engine (GKE)**
```bash
# Create cluster
gcloud container clusters create osint-cluster \
  --num-nodes 3 \
  --machine-type n1-standard-2 \
  --zone us-central1-a

# Deploy application
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml

# Check status
kubectl get pods
kubectl get services
```

#### **Compute Engine (VMs)**
```bash
# Create instance
gcloud compute instances create osint-vm \
  --image-family ubuntu-2004-lts \
  --image-project ubuntu-os-cloud \
  --machine-type n1-standard-2 \
  --zone us-central1-a

# SSH and setup
gcloud compute ssh osint-vm --zone us-central1-a
# Then run installation commands
```

### **Microsoft Azure**

#### **Container Instances**
```bash
# Create resource group
az group create --name osint-rg --location eastus

# Deploy container
az container create \
  --resource-group osint-rg \
  --name osint-container \
  --image your-registry/osint-visual-sat \
  --cpu 2 \
  --memory 4 \
  --ports 8000 \
  --dns-name-label osint-visual-sat \
  --environment-variables OSINT_DEVICE=cpu
```

#### **App Service**
```bash
# Create App Service plan
az appservice plan create \
  --name osint-plan \
  --resource-group osint-rg \
  --sku B1 \
  --is-linux

# Create web app
az webapp create \
  --resource-group osint-rg \
  --plan osint-plan \
  --name osint-visual-sat \
  --deployment-container-image-name your-registry/osint-visual-sat
```

#### **Azure Kubernetes Service (AKS)**
```bash
# Create AKS cluster
az aks create \
  --resource-group osint-rg \
  --name osint-aks \
  --node-count 3 \
  --enable-addons monitoring \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group osint-rg --name osint-aks

# Deploy application
kubectl apply -f k8s/
```

---

## 🖥️ **VPS Deployment**

### **Automated VPS Deployment**
```bash
# Contabo/DigitalOcean/Linode deployment
VPS_HOST=your-server.com cloud/contabo/deploy.sh

# With SSL certificate
VPS_HOST=your-server.com cloud/contabo/deploy.sh --ssl=yourdomain.com

# Skip initial setup (if already configured)
VPS_HOST=your-server.com cloud/contabo/deploy.sh --skip-setup

# Check deployment status
VPS_HOST=your-server.com cloud/contabo/deploy.sh --status
```

### **Manual VPS Setup**

#### **1. Server Preparation**
```bash
# Connect to server
ssh root@your-server.com

# Update system
apt update && apt upgrade -y

# Install dependencies
apt install -y python3 python3-pip python3-venv nginx docker.io docker-compose git curl

# Create user
useradd -m -s /bin/bash osint
usermod -aG docker osint
su - osint
```

#### **2. Application Setup**
```bash
# Clone repository
git clone https://github.com/your-repo/OSINTVisualSAT.git
cd OSINTVisualSAT

# Install application
python3 setup.py

# Test installation
python3 test_multiplatform.py
```

#### **3. Service Configuration**
```bash
# Create systemd service
sudo tee /etc/systemd/system/osint.service << EOF
[Unit]
Description=OSINT Visual SAT Service
After=network.target

[Service]
Type=simple
User=osint
Group=osint
WorkingDirectory=/home/osint/OSINTVisualSAT
Environment=PATH=/home/osint/OSINTVisualSAT/venv/bin
ExecStart=/home/osint/OSINTVisualSAT/venv/bin/python osint.py --server --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable osint
sudo systemctl start osint
sudo systemctl status osint
```

#### **4. Nginx Configuration**
```bash
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/osint << EOF
server {
    listen 80;
    server_name your-domain.com;
    
    client_max_body_size 50M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/osint /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

#### **5. SSL Certificate (Let's Encrypt)**
```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### **6. Firewall Configuration**
```bash
# Configure UFW
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

---

## 📱 **Mobile Deployment (Android/Termux)**

### **Automated Mobile Setup**
```bash
# In Termux app
pkg update && pkg upgrade
curl -O https://raw.githubusercontent.com/your-repo/OSINTVisualSAT/main/mobile/termux_setup.sh
chmod +x termux_setup.sh
./termux_setup.sh
```

### **Manual Mobile Setup**

#### **1. Termux Installation**
1. Install Termux from F-Droid (recommended) or Google Play Store
2. Open Termux and run initial setup

#### **2. System Setup**
```bash
# Update packages
pkg update && pkg upgrade -y

# Install dependencies
pkg install -y python python-pip git curl openssh rsync

# Install development tools
pkg install -y clang make cmake pkg-config

# Install media libraries
pkg install -y libjpeg-turbo libpng freetype ffmpeg
```

#### **3. Python Environment**
```bash
# Install Python packages
pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install opencv-python-headless
pip install numpy pandas scikit-learn
pip install transformers ultralytics faiss-cpu
pip install flask gunicorn
```

#### **4. Application Setup**
```bash
# Clone repository
git clone https://github.com/your-repo/OSINTVisualSAT.git
cd OSINTVisualSAT

# Setup storage permissions
termux-setup-storage

# Create mobile configuration
python -c "
import json
config = {
    'platform': 'android',
    'is_mobile': True,
    'device': 'cpu',
    'batch_size': 1,
    'num_workers': 1,
    'memory_limit': '512MB'
}
with open('mobile_config.json', 'w') as f:
    json.dump(config, f, indent=2)
"

# Test installation
python test_multiplatform.py
```

#### **5. Mobile Usage**
```bash
# Create launcher script
echo '#!/data/data/com.termux/files/usr/bin/bash
cd ~/OSINTVisualSAT
python osint.py "$@"' > ~/osint
chmod +x ~/osint

# Usage examples
~/osint image.jpg                    # Analyze image
~/osint --server --port 8080         # Start server
~/osint --batch *.jpg                # Batch processing
```

---

## 🔧 **Production Optimization**

### **Performance Tuning**

#### **CPU Optimization**
```bash
# Set CPU threads
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4

# Optimize batch size
export OSINT_BATCH_SIZE=4

# Enable CPU optimizations
export OSINT_DEVICE=cpu
```

#### **GPU Optimization**
```bash
# Enable GPU
export OSINT_DEVICE=cuda

# Optimize GPU memory
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Mixed precision training
export OSINT_MIXED_PRECISION=true
```

#### **Memory Optimization**
```bash
# Limit memory usage
export OSINT_MEMORY_LIMIT=4GB

# Enable memory mapping
export OSINT_MEMORY_MAP=true

# Garbage collection tuning
export PYTHONHASHSEED=0
```

### **Scaling Configuration**

#### **Horizontal Scaling**
```bash
# Docker Swarm
docker service scale osint-stack_osint-api=5

# Kubernetes
kubectl scale deployment osint-deployment --replicas=5

# Load balancer configuration (Nginx)
upstream osint_backend {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}
```

#### **Vertical Scaling**
```bash
# Increase container resources
docker run -d \
  --name osint-server \
  --cpus="4.0" \
  --memory="8g" \
  -p 8000:8000 \
  osint-visual-sat
```

### **Monitoring Setup**

#### **Application Monitoring**
```bash
# Enable metrics endpoint
python osint.py --server --metrics --port 8000

# Prometheus configuration
scrape_configs:
  - job_name: 'osint-visual-sat'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
```

#### **System Monitoring**
```bash
# Install monitoring tools
sudo apt install -y htop iotop nethogs

# System resource monitoring
htop                    # CPU and memory
iotop                   # Disk I/O
nethogs                 # Network usage
nvidia-smi              # GPU usage (if available)
```

#### **Log Monitoring**
```bash
# Centralized logging
sudo apt install -y rsyslog

# Log rotation
sudo tee /etc/logrotate.d/osint << EOF
/home/osint/OSINTVisualSAT/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    copytruncate
}
EOF
```

---

## 🔒 **Security Hardening**

### **Application Security**
```bash
# Enable HTTPS only
export OSINT_FORCE_HTTPS=true

# Set secure headers
export OSINT_SECURE_HEADERS=true

# Enable rate limiting
export OSINT_RATE_LIMIT=100

# Disable debug mode
export OSINT_DEBUG=false
```

### **System Security**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Configure firewall
sudo ufw enable
sudo ufw default deny incoming
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'

# Disable root login
sudo sed -i 's/PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
sudo systemctl restart ssh

# Install fail2ban
sudo apt install -y fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### **Container Security**
```bash
# Run as non-root user
docker run -d \
  --name osint-server \
  --user 1000:1000 \
  --read-only \
  --tmpfs /tmp \
  -p 8000:8000 \
  osint-visual-sat

# Security scanning
docker scan osint-visual-sat
```

---

## 📊 **Monitoring & Maintenance**

### **Health Checks**
```bash
# Application health
curl -f http://localhost:8000/health || exit 1

# Service status
systemctl is-active osint

# Container health
docker ps --filter "name=osint-server" --format "table {{.Names}}\t{{.Status}}"
```

### **Backup Strategy**
```bash
# Backup configuration
tar -czf osint-config-$(date +%Y%m%d).tar.gz config.json *.json

# Backup logs
tar -czf osint-logs-$(date +%Y%m%d).tar.gz logs/

# Database backup (if using)
pg_dump osint > osint-db-$(date +%Y%m%d).sql
```

### **Update Procedure**
```bash
# 1. Backup current installation
tar -czf osint-backup-$(date +%Y%m%d).tar.gz OSINTVisualSAT/

# 2. Pull latest changes
cd OSINTVisualSAT
git pull origin main

# 3. Update dependencies
pip install -r requirements.txt --upgrade

# 4. Test update
python test_multiplatform.py

# 5. Restart service
sudo systemctl restart osint

# 6. Verify deployment
curl -f http://localhost:8000/health
```

---

## 🆘 **Troubleshooting**

### **Common Deployment Issues**

#### **Port Already in Use**
```bash
# Find process using port
sudo lsof -i :8000
sudo netstat -tulpn | grep :8000

# Kill process
sudo kill -9 <PID>

# Use different port
python osint.py --server --port 8001
```

#### **Permission Denied**
```bash
# Fix file permissions
chmod +x install.sh
chmod +x cloud/contabo/deploy.sh

# Fix directory permissions
sudo chown -R osint:osint /home/osint/OSINTVisualSAT
```

#### **Out of Memory**
```bash
# Check memory usage
free -h
htop

# Reduce batch size
export OSINT_BATCH_SIZE=1

# Enable swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### **Model Download Failures**
```bash
# Clear cache
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch

# Manual download
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
python -c "from transformers import CLIPModel; CLIPModel.from_pretrained('openai/clip-vit-base-patch32')"
```

### **Performance Issues**
```bash
# Check system resources
htop
iotop
nvidia-smi

# Optimize for your system
export OMP_NUM_THREADS=$(nproc)
export OSINT_BATCH_SIZE=2
export OSINT_DEVICE=cpu
```

### **Network Issues**
```bash
# Check connectivity
curl -I http://localhost:8000/health

# Check firewall
sudo ufw status
sudo iptables -L

# Check DNS
nslookup your-domain.com
```

---

## 📞 **Support**

For deployment issues or questions:

1. **Check Documentation**: Review this guide and the main README
2. **Run Diagnostics**: `python test_multiplatform.py`
3. **Check Logs**: `journalctl -u osint -f`
4. **GitHub Issues**: [Report deployment issues](https://github.com/your-repo/OSINTVisualSAT/issues)
5. **Community**: [Join discussions](https://github.com/your-repo/OSINTVisualSAT/discussions)

---

**🚀 Happy Deploying! Your OSINT Visual SAT system is ready for production use.**
