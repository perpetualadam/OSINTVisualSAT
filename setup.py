#!/usr/bin/env python3
"""
Multi-platform setup script for OSINT Visual SAT.
Handles automated dependency installation across platforms and cloud providers.
"""

import os
import sys
import platform
import subprocess
import json
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Platform detection
PLATFORM = platform.system().lower()
ARCH = platform.machine().lower()
IS_ARM = 'arm' in ARCH or 'aarch64' in ARCH
IS_MOBILE = os.environ.get('TERMUX_VERSION') is not None
IS_CLOUD = any(provider in os.environ.get('CLOUD_PROVIDER', '').lower() 
               for provider in ['aws', 'gcp', 'azure', 'contabo', 'digitalocean'])

print(f"Detected: {PLATFORM} {ARCH} {'(ARM)' if IS_ARM else ''} {'(Mobile)' if IS_MOBILE else ''} {'(Cloud)' if IS_CLOUD else ''}")

class PlatformSetup:
    """Multi-platform setup manager."""
    
    def __init__(self):
        self.python_cmd = self.detect_python()
        self.pip_cmd = self.detect_pip()
        self.requirements = self.load_requirements()
    
    def detect_python(self) -> str:
        """Detect Python command."""
        for cmd in ['python3', 'python', 'python3.9', 'python3.10', 'python3.11']:
            try:
                result = subprocess.run([cmd, '--version'], capture_output=True, text=True)
                if result.returncode == 0 and 'Python 3.' in result.stdout:
                    return cmd
            except FileNotFoundError:
                continue
        raise RuntimeError("Python 3.x not found")
    
    def detect_pip(self) -> str:
        """Detect pip command."""
        for cmd in ['pip3', 'pip', f'{self.python_cmd} -m pip']:
            try:
                result = subprocess.run(cmd.split(), capture_output=True, text=True)
                if result.returncode == 0:
                    return cmd
            except FileNotFoundError:
                continue
        raise RuntimeError("pip not found")
    
    def load_requirements(self) -> Dict[str, List[str]]:
        """Load platform-specific requirements."""
        return {
            'base': [
                'torch>=2.0.0',
                'torchvision>=0.15.0',
                'numpy>=1.24.0',
                'pandas>=2.0.0',
                'opencv-python>=4.8.0',
                'Pillow>=9.5.0',
                'matplotlib>=3.7.0',
                'scikit-learn>=1.3.0',
                'tqdm>=4.65.0',
                'python-dateutil>=2.8.2'
            ],
            'ai': [
                'transformers>=4.30.0',
                'ultralytics>=8.0.0',
                'faiss-cpu>=1.7.4'
            ],
            'mobile': [
                'torch-mobile',
                'opencv-python-headless>=4.8.0'  # Headless for mobile
            ],
            'gpu': [
                'torch[cuda]>=2.0.0',
                'faiss-gpu>=1.7.4'
            ],
            'cloud': [
                'boto3>=1.28.0',  # AWS
                'google-cloud-storage>=2.10.0',  # GCP
                'azure-storage-blob>=12.17.0',  # Azure
                'requests>=2.31.0'  # Generic cloud APIs
            ]
        }
    
    def install_system_dependencies(self) -> bool:
        """Install system-level dependencies."""
        try:
            if PLATFORM == 'linux':
                return self._install_linux_deps()
            elif PLATFORM == 'darwin':
                return self._install_macos_deps()
            elif PLATFORM == 'windows':
                return self._install_windows_deps()
            else:
                print(f"⚠️  Unknown platform: {PLATFORM}")
                return True  # Continue anyway
        except Exception as e:
            print(f"❌ System dependency installation failed: {e}")
            return False
    
    def _install_linux_deps(self) -> bool:
        """Install Linux system dependencies."""
        if IS_MOBILE:  # Termux
            deps = ['python', 'python-pip', 'opencv', 'ffmpeg', 'git']
            cmd = ['pkg', 'install', '-y'] + deps
        else:
            # Detect package manager
            if self._command_exists('apt-get'):
                deps = ['python3-pip', 'python3-dev', 'libopencv-dev', 'ffmpeg', 'git', 'curl']
                cmd = ['sudo', 'apt-get', 'install', '-y'] + deps
            elif self._command_exists('yum'):
                deps = ['python3-pip', 'python3-devel', 'opencv-devel', 'ffmpeg', 'git', 'curl']
                cmd = ['sudo', 'yum', 'install', '-y'] + deps
            elif self._command_exists('pacman'):
                deps = ['python-pip', 'opencv', 'ffmpeg', 'git', 'curl']
                cmd = ['sudo', 'pacman', '-S', '--noconfirm'] + deps
            else:
                print("⚠️  Unknown Linux package manager")
                return True
        
        return self._run_command(cmd)
    
    def _install_macos_deps(self) -> bool:
        """Install macOS system dependencies."""
        if not self._command_exists('brew'):
            print("Installing Homebrew...")
            install_brew = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
            if not self._run_command(install_brew, shell=True):
                return False
        
        deps = ['python@3.11', 'opencv', 'ffmpeg', 'git']
        return self._run_command(['brew', 'install'] + deps)
    
    def _install_windows_deps(self) -> bool:
        """Install Windows system dependencies."""
        print("ℹ️  For Windows, ensure you have:")
        print("  - Python 3.9+ from python.org")
        print("  - Git from git-scm.com")
        print("  - Visual Studio Build Tools (for some packages)")
        return True
    
    def install_python_dependencies(self) -> bool:
        """Install Python dependencies based on platform."""
        try:
            # Upgrade pip first
            self._run_command([self.pip_cmd, 'install', '--upgrade', 'pip'])
            
            # Base requirements
            packages = self.requirements['base'].copy()
            
            # Platform-specific additions
            if IS_MOBILE:
                packages.extend(self.requirements['mobile'])
                packages = [p for p in packages if 'opencv-python' not in p]  # Use headless
                packages.append('opencv-python-headless>=4.8.0')
            
            # GPU support (if available and not mobile)
            if not IS_MOBILE and self._has_gpu():
                packages.extend(self.requirements['gpu'])
                packages = [p for p in packages if 'faiss-cpu' not in p]  # Use GPU version
            
            # Cloud support
            if IS_CLOUD:
                packages.extend(self.requirements['cloud'])
            
            # AI/ML packages
            packages.extend(self.requirements['ai'])
            
            # Install packages
            for package in packages:
                print(f"Installing {package}...")
                if not self._install_package(package):
                    print(f"⚠️  Failed to install {package}, continuing...")
            
            return True
        except Exception as e:
            print(f"❌ Python dependency installation failed: {e}")
            return False
    
    def _install_package(self, package: str) -> bool:
        """Install a single Python package with retries."""
        for attempt in range(3):
            try:
                cmd = [self.pip_cmd, 'install', package]
                if IS_MOBILE:
                    cmd.extend(['--no-deps', '--force-reinstall'])
                
                if self._run_command(cmd):
                    return True
                print(f"Retry {attempt + 1}/3 for {package}")
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
        return False
    
    def _has_gpu(self) -> bool:
        """Check if GPU is available."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            # Check for NVIDIA GPU
            return self._command_exists('nvidia-smi')
    
    def _command_exists(self, command: str) -> bool:
        """Check if command exists."""
        try:
            subprocess.run([command, '--version'], capture_output=True)
            return True
        except FileNotFoundError:
            return False
    
    def _run_command(self, cmd: List[str], shell: bool = False) -> bool:
        """Run system command."""
        try:
            if shell and isinstance(cmd, str):
                result = subprocess.run(cmd, shell=True, check=True)
            else:
                result = subprocess.run(cmd, check=True)
            return result.returncode == 0
        except subprocess.CalledProcessError as e:
            print(f"Command failed: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
            print(f"Error: {e}")
            return False
        except Exception as e:
            print(f"Unexpected error: {e}")
            return False

def create_platform_config():
    """Create platform-specific configuration."""
    config = {
        'platform': PLATFORM,
        'architecture': ARCH,
        'is_mobile': IS_MOBILE,
        'is_cloud': IS_CLOUD,
        'device': 'cpu',  # Default
        'batch_size': 1 if IS_MOBILE else 4,
        'num_workers': 1 if IS_MOBILE else 4,
        'memory_limit': '512MB' if IS_MOBILE else '4GB'
    }
    
    # GPU detection
    try:
        import torch
        if torch.cuda.is_available():
            config['device'] = 'cuda'
            config['gpu_memory'] = torch.cuda.get_device_properties(0).total_memory
    except ImportError:
        pass
    
    # Save platform config
    with open('platform_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Platform configuration saved to platform_config.json")
    return config

def main():
    """Main setup function."""
    print("🚀 OSINT Visual SAT Multi-Platform Setup")
    print("=" * 50)
    
    try:
        # Initialize setup
        setup = PlatformSetup()
        
        # Install system dependencies
        print("\n📦 Installing system dependencies...")
        if not setup.install_system_dependencies():
            print("⚠️  System dependency installation had issues, continuing...")
        
        # Install Python dependencies
        print("\n🐍 Installing Python dependencies...")
        if not setup.install_python_dependencies():
            print("❌ Python dependency installation failed")
            return False
        
        # Create platform configuration
        print("\n⚙️  Creating platform configuration...")
        create_platform_config()
        
        # Create directories
        print("\n📁 Creating directories...")
        dirs = ['street/images', 'satellite/sentinel_tiles', 'outputs', 'logs', 'models', 'cache']
        for directory in dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        print("\n✅ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run: python osint.py --help")
        print("2. Test: python test_streamlined.py")
        print("3. Example: python example_usage.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
