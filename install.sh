#!/bin/bash
# Multi-platform installation script for OSINT Visual SAT
# Supports Linux, macOS, Windows (WSL), Mobile (Termux), and Cloud platforms

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Platform detection
detect_platform() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if [[ -n "$TERMUX_VERSION" ]]; then
            PLATFORM="termux"
        else
            PLATFORM="linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        PLATFORM="macos"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        PLATFORM="windows"
    else
        PLATFORM="unknown"
    fi
    
    # Architecture detection
    ARCH=$(uname -m)
    case $ARCH in
        x86_64) ARCH="amd64" ;;
        aarch64|arm64) ARCH="arm64" ;;
        armv7l) ARCH="arm" ;;
    esac
    
    # Cloud detection
    CLOUD_PROVIDER=""
    if [[ -n "$AWS_EXECUTION_ENV" ]] || [[ -n "$AWS_LAMBDA_FUNCTION_NAME" ]]; then
        CLOUD_PROVIDER="aws"
    elif [[ -n "$GOOGLE_CLOUD_PROJECT" ]]; then
        CLOUD_PROVIDER="gcp"
    elif [[ -n "$WEBSITE_SITE_NAME" ]]; then
        CLOUD_PROVIDER="azure"
    fi
    
    echo -e "${BLUE}Detected Platform:${NC} $PLATFORM ($ARCH)"
    if [[ -n "$CLOUD_PROVIDER" ]]; then
        echo -e "${BLUE}Cloud Provider:${NC} $CLOUD_PROVIDER"
    fi
}

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install system dependencies
install_system_deps() {
    log "Installing system dependencies..."
    
    case $PLATFORM in
        "linux")
            if command_exists apt-get; then
                sudo apt-get update
                sudo apt-get install -y python3 python3-pip python3-dev \
                    libopencv-dev ffmpeg git curl build-essential \
                    libatlas-base-dev liblapack-dev libblas-dev
            elif command_exists yum; then
                sudo yum update -y
                sudo yum install -y python3 python3-pip python3-devel \
                    opencv-devel ffmpeg git curl gcc gcc-c++ \
                    atlas-devel lapack-devel blas-devel
            elif command_exists pacman; then
                sudo pacman -Syu --noconfirm
                sudo pacman -S --noconfirm python python-pip opencv ffmpeg git curl base-devel
            else
                error "Unsupported Linux distribution"
                return 1
            fi
            ;;
        "macos")
            if ! command_exists brew; then
                log "Installing Homebrew..."
                /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            fi
            brew update
            brew install python@3.11 opencv ffmpeg git
            ;;
        "termux")
            pkg update
            pkg install -y python python-pip opencv ffmpeg git curl
            ;;
        "windows")
            warning "For Windows, please ensure you have:"
            warning "- Python 3.9+ from python.org"
            warning "- Git from git-scm.com"
            warning "- Visual Studio Build Tools"
            ;;
        *)
            error "Unsupported platform: $PLATFORM"
            return 1
            ;;
    esac
}

# Install Python dependencies
install_python_deps() {
    log "Installing Python dependencies..."
    
    # Upgrade pip
    python3 -m pip install --upgrade pip
    
    # Install based on platform
    if [[ "$PLATFORM" == "termux" ]]; then
        # Mobile/ARM optimizations
        pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
        pip install opencv-python-headless
        pip install -r requirements.txt --no-deps
    elif [[ "$ARCH" == "arm64" ]] || [[ "$ARCH" == "arm" ]]; then
        # ARM optimizations
        pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
        pip install -r requirements.txt
    else
        # Standard installation
        pip install -r requirements.txt
    fi
}

# Setup directories
setup_directories() {
    log "Setting up directories..."
    
    mkdir -p street/images
    mkdir -p satellite/sentinel_tiles
    mkdir -p outputs
    mkdir -p logs
    mkdir -p models
    mkdir -p cache
    
    # Set permissions
    chmod 755 street satellite outputs logs models cache
}

# Download models
download_models() {
    log "Downloading AI models..."
    
    # Create models directory
    mkdir -p models
    
    # Download YOLO model (will be downloaded automatically on first use)
    python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')" 2>/dev/null || true
    
    # Pre-download CLIP model
    python3 -c "from transformers import CLIPModel; CLIPModel.from_pretrained('openai/clip-vit-base-patch32')" 2>/dev/null || true
    
    log "Models downloaded successfully"
}

# Create configuration
create_config() {
    log "Creating platform-specific configuration..."
    
    # Run Python setup to create platform config
    python3 -c "
import json
import platform
import os

config = {
    'platform': platform.system().lower(),
    'architecture': platform.machine(),
    'is_mobile': bool(os.environ.get('TERMUX_VERSION')),
    'device': 'cpu',
    'batch_size': 1 if os.environ.get('TERMUX_VERSION') else 4,
    'num_workers': 1 if os.environ.get('TERMUX_VERSION') else 4
}

# GPU detection
try:
    import torch
    if torch.cuda.is_available():
        config['device'] = 'cuda'
        config['gpu_count'] = torch.cuda.device_count()
except ImportError:
    pass

with open('platform_config.json', 'w') as f:
    json.dump(config, f, indent=2)

print('Platform configuration created')
"
}

# Install Docker (optional)
install_docker() {
    if [[ "$1" == "--docker" ]]; then
        log "Installing Docker..."
        
        case $PLATFORM in
            "linux")
                curl -fsSL https://get.docker.com -o get-docker.sh
                sh get-docker.sh
                sudo usermod -aG docker $USER
                rm get-docker.sh
                ;;
            "macos")
                warning "Please install Docker Desktop from docker.com"
                ;;
            "termux")
                warning "Docker not supported on Termux"
                ;;
        esac
    fi
}

# Test installation
test_installation() {
    log "Testing installation..."
    
    # Test Python imports
    python3 -c "
try:
    import torch
    import cv2
    import numpy as np
    from transformers import CLIPModel
    print('✅ Core dependencies imported successfully')
except ImportError as e:
    print(f'❌ Import failed: {e}')
    exit(1)
"
    
    # Test OSINT agent
    if python3 -c "from osint import OSINTAgent; agent = OSINTAgent(); print('✅ OSINT Agent initialized')"; then
        log "Installation test passed!"
    else
        error "Installation test failed!"
        return 1
    fi
}

# Main installation function
main() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                    OSINT Visual SAT                          ║"
    echo "║              Multi-Platform Installation                     ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Parse arguments
    INSTALL_DOCKER=false
    SKIP_SYSTEM=false
    
    for arg in "$@"; do
        case $arg in
            --docker) INSTALL_DOCKER=true ;;
            --skip-system) SKIP_SYSTEM=true ;;
            --help)
                echo "Usage: $0 [options]"
                echo "Options:"
                echo "  --docker       Install Docker"
                echo "  --skip-system  Skip system dependency installation"
                echo "  --help         Show this help"
                exit 0
                ;;
        esac
    done
    
    # Detect platform
    detect_platform
    
    # Installation steps
    if [[ "$SKIP_SYSTEM" != true ]]; then
        install_system_deps || { error "System dependency installation failed"; exit 1; }
    fi
    
    install_python_deps || { error "Python dependency installation failed"; exit 1; }
    setup_directories
    download_models
    create_config
    
    if [[ "$INSTALL_DOCKER" == true ]]; then
        install_docker --docker
    fi
    
    test_installation || { error "Installation test failed"; exit 1; }
    
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                 Installation Complete!                      ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo "Next steps:"
    echo "1. Test: python3 osint.py --help"
    echo "2. Run server: python3 osint.py --server"
    echo "3. Analyze image: python3 osint.py image.jpg"
    
    if [[ "$INSTALL_DOCKER" == true ]]; then
        echo "4. Docker: docker-compose -f cloud/docker-compose.yml up"
    fi
}

# Run main function
main "$@"
