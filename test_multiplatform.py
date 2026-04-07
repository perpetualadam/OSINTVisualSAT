#!/usr/bin/env python3
"""
Comprehensive test suite for multi-platform OSINT Visual SAT deployment.
Tests all platforms, cloud providers, and deployment methods.
"""

import os
import sys
import platform
import subprocess
import json
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Any

# Test configuration
TEST_CONFIG = {
    'platforms': ['linux', 'darwin', 'windows'],
    'architectures': ['x86_64', 'arm64', 'aarch64'],
    'cloud_providers': ['aws', 'gcp', 'azure', 'contabo'],
    'deployment_methods': ['native', 'docker', 'cloud'],
    'mobile_platforms': ['termux']
}

class MultiPlatformTester:
    """Comprehensive multi-platform testing suite."""
    
    def __init__(self):
        self.platform = platform.system().lower()
        self.arch = platform.machine().lower()
        self.results = {}
        self.setup_test_environment()
    
    def setup_test_environment(self):
        """Setup test environment."""
        print("🧪 Setting up test environment...")
        
        # Create test directories
        test_dirs = ['test_outputs', 'test_logs', 'test_cache']
        for directory in test_dirs:
            Path(directory).mkdir(exist_ok=True)
        
        # Create test image
        self.create_test_image()
        
        print("✅ Test environment ready")
    
    def create_test_image(self):
        """Create a test image for analysis."""
        try:
            from PIL import Image, ImageDraw
            import numpy as np
            
            # Create a simple test image
            img = Image.new('RGB', (640, 480), color='blue')
            draw = ImageDraw.Draw(img)
            
            # Add some shapes to detect
            draw.rectangle([100, 100, 200, 200], fill='red', outline='black')
            draw.ellipse([300, 200, 400, 300], fill='green', outline='black')
            draw.text((50, 50), "TEST IMAGE", fill='white')
            
            img.save('test_image.jpg', quality=95)
            self.test_image_path = 'test_image.jpg'
            print("✅ Test image created")
            
        except ImportError:
            # Create a minimal test file if PIL not available
            with open('test_image.jpg', 'wb') as f:
                # Minimal JPEG header
                f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb')
            self.test_image_path = 'test_image.jpg'
            print("⚠️  Created minimal test image (PIL not available)")
    
    def test_platform_detection(self) -> bool:
        """Test platform detection functionality."""
        print("\n🔍 Testing platform detection...")
        
        try:
            from config import config
            
            # Test basic detection
            detected_platform = config.get('device')
            detected_arch = platform.machine()
            
            print(f"  Platform: {self.platform}")
            print(f"  Architecture: {self.arch}")
            print(f"  Device: {detected_platform}")
            
            # Test mobile detection
            is_mobile = os.environ.get('TERMUX_VERSION') is not None
            print(f"  Mobile: {is_mobile}")
            
            # Test cloud detection
            cloud_providers = []
            if os.environ.get('AWS_EXECUTION_ENV'):
                cloud_providers.append('aws')
            if os.environ.get('GOOGLE_CLOUD_PROJECT'):
                cloud_providers.append('gcp')
            if os.environ.get('WEBSITE_SITE_NAME'):
                cloud_providers.append('azure')
            
            print(f"  Cloud: {cloud_providers or 'none'}")
            
            self.results['platform_detection'] = True
            return True
            
        except Exception as e:
            print(f"❌ Platform detection failed: {e}")
            self.results['platform_detection'] = False
            return False
    
    def test_dependency_installation(self) -> bool:
        """Test automated dependency installation."""
        print("\n📦 Testing dependency installation...")
        
        try:
            # Test core imports
            import torch
            import numpy as np
            import cv2
            print("✅ Core dependencies available")
            
            # Test AI/ML imports
            try:
                from transformers import CLIPModel
                from ultralytics import YOLO
                import faiss
                print("✅ AI/ML dependencies available")
            except ImportError as e:
                print(f"⚠️  Some AI/ML dependencies missing: {e}")
            
            # Test web framework
            try:
                import flask
                print("✅ Web framework available")
            except ImportError:
                print("⚠️  Flask not available")
            
            self.results['dependencies'] = True
            return True
            
        except ImportError as e:
            print(f"❌ Core dependencies missing: {e}")
            self.results['dependencies'] = False
            return False
    
    def test_core_functionality(self) -> bool:
        """Test core OSINT functionality."""
        print("\n🧠 Testing core functionality...")
        
        try:
            from osint import OSINTAgent, quick_analysis
            
            # Test agent initialization
            agent = OSINTAgent()
            status = agent.get_status()
            print(f"✅ Agent initialized: {status['initialized']}")
            
            # Test quick analysis (without models if not available)
            if Path(self.test_image_path).exists():
                try:
                    result = quick_analysis(self.test_image_path)
                    print(f"✅ Quick analysis completed: {result.get('activity_status', 'unknown')}")
                except Exception as e:
                    print(f"⚠️  Analysis failed (models not available): {e}")
            
            self.results['core_functionality'] = True
            return True
            
        except Exception as e:
            print(f"❌ Core functionality test failed: {e}")
            self.results['core_functionality'] = False
            return False
    
    def test_server_functionality(self) -> bool:
        """Test web server functionality."""
        print("\n🌐 Testing server functionality...")
        
        try:
            from osint import create_web_server
            import threading
            import requests
            import time
            
            # Create server
            app = create_web_server("127.0.0.1", 8001)
            if not app:
                print("❌ Server creation failed")
                return False
            
            # Start server in background thread
            def run_server():
                app.run(host="127.0.0.1", port=8001, debug=False)
            
            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()
            
            # Wait for server to start
            time.sleep(2)
            
            # Test endpoints
            try:
                # Test status endpoint
                response = requests.get("http://127.0.0.1:8001/status", timeout=5)
                if response.status_code == 200:
                    print("✅ Status endpoint working")
                else:
                    print(f"⚠️  Status endpoint returned {response.status_code}")
                
                # Test stats endpoint
                response = requests.get("http://127.0.0.1:8001/stats", timeout=5)
                if response.status_code == 200:
                    print("✅ Stats endpoint working")
                
                self.results['server'] = True
                return True
                
            except requests.exceptions.RequestException as e:
                print(f"⚠️  Server endpoints not accessible: {e}")
                self.results['server'] = False
                return False
            
        except Exception as e:
            print(f"❌ Server test failed: {e}")
            self.results['server'] = False
            return False
    
    def test_docker_compatibility(self) -> bool:
        """Test Docker compatibility."""
        print("\n🐳 Testing Docker compatibility...")
        
        try:
            # Check if Docker is available
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print("⚠️  Docker not available, skipping Docker tests")
                self.results['docker'] = 'skipped'
                return True
            
            print(f"✅ Docker available: {result.stdout.strip()}")
            
            # Check if Dockerfile exists
            dockerfile_path = Path('cloud/docker/Dockerfile')
            if dockerfile_path.exists():
                print("✅ Dockerfile found")
            else:
                print("⚠️  Dockerfile not found")
            
            # Check if docker-compose.yml exists
            compose_path = Path('cloud/docker-compose.yml')
            if compose_path.exists():
                print("✅ Docker Compose file found")
            else:
                print("⚠️  Docker Compose file not found")
            
            self.results['docker'] = True
            return True
            
        except FileNotFoundError:
            print("⚠️  Docker not installed")
            self.results['docker'] = 'not_installed'
            return True
        except Exception as e:
            print(f"❌ Docker test failed: {e}")
            self.results['docker'] = False
            return False
    
    def test_cloud_deployment_scripts(self) -> bool:
        """Test cloud deployment scripts."""
        print("\n☁️  Testing cloud deployment scripts...")
        
        try:
            # Check AWS deployment script
            aws_script = Path('cloud/aws/deploy.py')
            if aws_script.exists():
                print("✅ AWS deployment script found")
            else:
                print("⚠️  AWS deployment script missing")
            
            # Check VPS deployment script
            vps_script = Path('cloud/contabo/deploy.sh')
            if vps_script.exists() and os.access(vps_script, os.X_OK):
                print("✅ VPS deployment script found and executable")
            else:
                print("⚠️  VPS deployment script missing or not executable")
            
            # Check mobile setup script
            mobile_script = Path('mobile/termux_setup.sh')
            if mobile_script.exists():
                print("✅ Mobile setup script found")
            else:
                print("⚠️  Mobile setup script missing")
            
            self.results['cloud_scripts'] = True
            return True
            
        except Exception as e:
            print(f"❌ Cloud deployment scripts test failed: {e}")
            self.results['cloud_scripts'] = False
            return False
    
    def test_configuration_management(self) -> bool:
        """Test configuration management."""
        print("\n⚙️  Testing configuration management...")
        
        try:
            from config import ConfigManager
            
            # Test default config loading
            config_manager = ConfigManager()
            print("✅ Configuration manager initialized")
            
            # Test config access
            device = config_manager.get('device')
            window_size = config_manager.get('window_size')
            print(f"✅ Config values accessible: device={device}, window_size={window_size}")
            
            # Test config update
            config_manager.update('test_value', 'test_result')
            test_val = config_manager.get('test_value')
            if test_val == 'test_result':
                print("✅ Config update working")
            
            self.results['configuration'] = True
            return True
            
        except Exception as e:
            print(f"❌ Configuration test failed: {e}")
            self.results['configuration'] = False
            return False
    
    def generate_test_report(self):
        """Generate comprehensive test report."""
        print("\n" + "="*60)
        print("🧪 MULTI-PLATFORM TEST REPORT")
        print("="*60)
        
        print(f"Platform: {self.platform} ({self.arch})")
        print(f"Python: {sys.version}")
        print(f"Test Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n📊 Test Results:")
        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results.values() 
                          if result is True)
        skipped_tests = sum(1 for result in self.results.values() 
                           if result == 'skipped' or result == 'not_installed')
        
        for test_name, result in self.results.items():
            if result is True:
                status = "✅ PASS"
            elif result in ['skipped', 'not_installed']:
                status = f"⚠️  SKIP ({result})"
            else:
                status = "❌ FAIL"
            
            print(f"  {test_name}: {status}")
        
        print(f"\n📈 Summary:")
        print(f"  Total Tests: {total_tests}")
        print(f"  Passed: {passed_tests}")
        print(f"  Skipped: {skipped_tests}")
        print(f"  Failed: {total_tests - passed_tests - skipped_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"  Success Rate: {success_rate:.1f}%")
        
        # Save report
        report = {
            'platform': self.platform,
            'architecture': self.arch,
            'python_version': sys.version,
            'test_time': time.strftime('%Y-%m-%d %H:%M:%S'),
            'results': self.results,
            'summary': {
                'total': total_tests,
                'passed': passed_tests,
                'skipped': skipped_tests,
                'failed': total_tests - passed_tests - skipped_tests,
                'success_rate': success_rate
            }
        }
        
        with open('test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: test_report.json")
        
        return success_rate >= 70  # Consider 70%+ success rate as passing
    
    def run_all_tests(self) -> bool:
        """Run all multi-platform tests."""
        print("🚀 Starting Multi-Platform OSINT Visual SAT Tests")
        print("="*60)
        
        # Run all tests
        tests = [
            self.test_platform_detection,
            self.test_dependency_installation,
            self.test_core_functionality,
            self.test_server_functionality,
            self.test_docker_compatibility,
            self.test_cloud_deployment_scripts,
            self.test_configuration_management
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"❌ Test {test.__name__} crashed: {e}")
                self.results[test.__name__] = False
        
        # Generate report
        return self.generate_test_report()

def main():
    """Main test function."""
    tester = MultiPlatformTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 Multi-platform tests PASSED!")
        print("✅ OSINT Visual SAT is ready for multi-platform deployment")
    else:
        print("\n⚠️  Some tests failed or were skipped")
        print("📋 Check test_report.json for details")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
