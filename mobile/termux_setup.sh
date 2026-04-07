#!/data/data/com.termux/files/usr/bin/bash
# Termux-specific setup script for OSINT Visual SAT on Android
# Optimized for mobile devices with limited resources

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if running in Termux
check_termux() {
    if [[ -z "$TERMUX_VERSION" ]]; then
        error "This script is designed for Termux on Android"
        error "Please install Termux from F-Droid or Google Play Store"
        exit 1
    fi
    
    log "Detected Termux version: $TERMUX_VERSION"
    log "Android version: $(getprop ro.build.version.release)"
    log "Device: $(getprop ro.product.model)"
}

# Setup Termux environment
setup_termux() {
    log "Setting up Termux environment..."
    
    # Update packages
    pkg update -y
    pkg upgrade -y
    
    # Install essential packages
    pkg install -y \
        python \
        python-pip \
        git \
        curl \
        wget \
        openssh \
        rsync \
        termux-api \
        termux-tools
    
    # Install development tools
    pkg install -y \
        clang \
        make \
        cmake \
        pkg-config \
        libjpeg-turbo \
        libpng \
        freetype
    
    # Install media libraries (lightweight versions)
    pkg install -y \
        ffmpeg \
        imagemagick
    
    log "✅ Termux environment setup complete"
}

# Install Python dependencies with mobile optimizations
install_python_deps() {
    log "Installing Python dependencies (mobile optimized)..."
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install core dependencies with mobile optimizations
    log "Installing PyTorch (CPU-only, mobile optimized)..."
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
    
    log "Installing computer vision libraries..."
    pip install opencv-python-headless  # Headless version for mobile
    pip install Pillow
    
    log "Installing data processing libraries..."
    pip install numpy pandas scikit-learn
    pip install matplotlib seaborn
    
    log "Installing AI/ML libraries..."
    # Install transformers with reduced dependencies
    pip install transformers --no-deps
    pip install tokenizers
    pip install huggingface-hub
    
    # Install FAISS CPU version
    pip install faiss-cpu
    
    # Install YOLOv8 with mobile optimizations
    pip install ultralytics
    
    # Install web framework
    pip install flask gunicorn
    
    # Install utilities
    pip install tqdm python-dateutil requests
    
    log "✅ Python dependencies installed"
}

# Create mobile-optimized configuration
create_mobile_config() {
    log "Creating mobile-optimized configuration..."
    
    cat > mobile_config.json << 'EOF'
{
  "platform": "android",
  "is_mobile": true,
  "device": "cpu",
  "batch_size": 1,
  "num_workers": 1,
  "memory_limit": "512MB",
  "cache_size": "100MB",
  "model_precision": "fp16",
  "image_max_size": 640,
  "confidence_threshold": 0.3,
  "neural_network": {
    "hidden_dim": 128,
    "dropout": 0.1,
    "use_lightweight": true
  },
  "mobile_optimizations": {
    "reduce_model_size": true,
    "quantization": true,
    "pruning": false,
    "cache_embeddings": true,
    "lazy_loading": true
  },
  "storage": {
    "max_log_size": "10MB",
    "max_cache_files": 100,
    "compress_outputs": true
  }
}
EOF
    
    log "✅ Mobile configuration created"
}

# Setup storage and permissions
setup_storage() {
    log "Setting up storage and permissions..."
    
    # Request storage permission
    termux-setup-storage
    
    # Create app directories in shared storage
    mkdir -p ~/storage/shared/OSINT
    mkdir -p ~/storage/shared/OSINT/images
    mkdir -p ~/storage/shared/OSINT/outputs
    mkdir -p ~/storage/shared/OSINT/logs
    
    # Create symlinks for easy access
    ln -sf ~/storage/shared/OSINT/images street/images
    ln -sf ~/storage/shared/OSINT/outputs outputs
    ln -sf ~/storage/shared/OSINT/logs logs
    
    # Create cache directory (internal storage)
    mkdir -p cache
    mkdir -p models
    
    log "✅ Storage setup complete"
}

# Download lightweight models
download_mobile_models() {
    log "Downloading mobile-optimized models..."
    
    # Create Python script to download models
    cat > download_models.py << 'EOF'
import os
import torch
from transformers import CLIPModel, CLIPProcessor
from ultralytics import YOLO

# Set mobile optimizations
torch.set_num_threads(2)  # Limit threads for mobile
os.environ['OMP_NUM_THREADS'] = '2'

print("Downloading CLIP model (mobile optimized)...")
try:
    model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
    processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    
    # Save in mobile-optimized format
    model.save_pretrained("models/clip", safe_serialization=True)
    processor.save_pretrained("models/clip")
    print("✅ CLIP model downloaded")
except Exception as e:
    print(f"❌ CLIP download failed: {e}")

print("Downloading YOLO model (nano version for mobile)...")
try:
    yolo = YOLO("yolov8n.pt")  # Nano version - smallest
    print("✅ YOLO model downloaded")
except Exception as e:
    print(f"❌ YOLO download failed: {e}")

print("Model download complete!")
EOF
    
    python download_models.py
    rm download_models.py
    
    log "✅ Mobile models downloaded"
}

# Create mobile launcher script
create_launcher() {
    log "Creating mobile launcher script..."
    
    cat > osint_mobile.py << 'EOF'
#!/usr/bin/env python3
"""
Mobile launcher for OSINT Visual SAT on Android/Termux.
Includes mobile-specific optimizations and UI.
"""

import os
import sys
import torch
import logging
from pathlib import Path

# Mobile optimizations
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['MKL_NUM_THREADS'] = '2'
torch.set_num_threads(2)

# Import OSINT modules
from osint import OSINTAgent, quick_analysis

class MobileOSINTAgent(OSINTAgent):
    """Mobile-optimized OSINT Agent."""
    
    def __init__(self):
        # Load mobile config
        super().__init__(config_path="mobile_config.json")
        self.mobile_mode = True
    
    def process_image_mobile(self, image_path: str):
        """Mobile-optimized image processing."""
        try:
            # Resize image if too large
            from PIL import Image
            img = Image.open(image_path)
            
            # Limit image size for mobile
            max_size = 640
            if max(img.size) > max_size:
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                temp_path = "temp_resized.jpg"
                img.save(temp_path, quality=85)
                image_path = temp_path
            
            # Process with standard pipeline
            result = self.process_image(image_path)
            
            # Clean up temp file
            if image_path == "temp_resized.jpg":
                os.unlink(temp_path)
            
            return result
        except Exception as e:
            return {"error": f"Mobile processing failed: {e}"}

def mobile_cli():
    """Mobile command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='OSINT Visual SAT - Mobile Edition')
    parser.add_argument('image', nargs='?', help='Image path or camera capture')
    parser.add_argument('--camera', action='store_true', help='Capture from camera')
    parser.add_argument('--gallery', action='store_true', help='Select from gallery')
    parser.add_argument('--server', action='store_true', help='Start mobile server')
    parser.add_argument('--port', type=int, default=8080, help='Server port')
    
    args = parser.parse_args()
    
    agent = MobileOSINTAgent()
    
    if args.server:
        print(f"🚀 Starting mobile server on port {args.port}")
        print(f"📱 Access via: http://localhost:{args.port}")
        # Start Flask server
        from osint import create_web_server
        app = create_web_server("0.0.0.0", args.port)
        if app:
            app.run(host="0.0.0.0", port=args.port, debug=False)
    
    elif args.camera:
        print("📸 Camera capture not implemented yet")
        print("Please use --gallery or provide image path")
    
    elif args.gallery:
        print("🖼️  Gallery selection not implemented yet")
        print("Please provide image path directly")
    
    elif args.image:
        print(f"🔍 Analyzing: {args.image}")
        result = agent.process_image_mobile(args.image)
        
        print("\n" + "="*50)
        print("📱 MOBILE OSINT ANALYSIS RESULTS")
        print("="*50)
        print(f"📍 Coordinates: {result.get('coordinates', 'N/A')}")
        print(f"⚠️  Activity: {result.get('activity_status', 'N/A')}")
        print(f"📊 Escalation: {result.get('escalation_score', 'N/A')}")
        print(f"🎯 Detections: {result.get('detections', 'N/A')}")
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
        
        print("="*50)
    
    else:
        parser.print_help()

if __name__ == "__main__":
    mobile_cli()
EOF
    
    chmod +x osint_mobile.py
    
    log "✅ Mobile launcher created"
}

# Setup Termux services
setup_services() {
    log "Setting up Termux services..."
    
    # Create service script
    mkdir -p ~/.termux/boot
    
    cat > ~/.termux/boot/osint-service << 'EOF'
#!/data/data/com.termux/files/usr/bin/bash
# Auto-start OSINT service on Termux boot

cd ~/osint-visual-sat
python osint_mobile.py --server --port 8080 > logs/mobile.log 2>&1 &
EOF
    
    chmod +x ~/.termux/boot/osint-service
    
    # Create shortcut script
    cat > ~/osint << 'EOF'
#!/data/data/com.termux/files/usr/bin/bash
cd ~/osint-visual-sat
python osint_mobile.py "$@"
EOF
    
    chmod +x ~/osint
    
    log "✅ Termux services configured"
}

# Test mobile installation
test_mobile() {
    log "Testing mobile installation..."
    
    python -c "
import torch
import cv2
import numpy as np
from transformers import CLIPModel
print('✅ Core dependencies work on mobile')

# Test mobile optimizations
torch.set_num_threads(2)
print(f'✅ PyTorch threads limited to: {torch.get_num_threads()}')

# Test OSINT agent
try:
    from osint import OSINTAgent
    agent = OSINTAgent()
    print('✅ OSINT Agent works on mobile')
except Exception as e:
    print(f'❌ OSINT Agent failed: {e}')
"
    
    log "✅ Mobile installation test complete"
}

# Main function
main() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║              OSINT Visual SAT - Mobile Edition              ║"
    echo "║                    Termux Setup Script                      ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    check_termux
    setup_termux
    install_python_deps
    create_mobile_config
    setup_storage
    download_mobile_models
    create_launcher
    setup_services
    test_mobile
    
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║              Mobile Setup Complete! 📱                      ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo "📱 Mobile Usage:"
    echo "  Analyze image: ~/osint image.jpg"
    echo "  Start server:  ~/osint --server"
    echo "  Full command:  python osint_mobile.py --help"
    echo ""
    echo "📁 Storage locations:"
    echo "  Images: ~/storage/shared/OSINT/images/"
    echo "  Outputs: ~/storage/shared/OSINT/outputs/"
    echo "  Logs: ~/storage/shared/OSINT/logs/"
    echo ""
    echo "🌐 Server will be available at: http://localhost:8080"
}

# Run main function
main "$@"
