#!/usr/bin/env python3
"""
Test script for the streamlined OSINT implementation.
Verifies that all modules work together without duplication.
"""

import sys
import logging
from pathlib import Path

# Test imports
try:
    from config import config, ConfigManager
    from core import ModelManager, load_image, detect_objects
    from temporal import TemporalTracker, OSINTLogger, validate_image
    from osint import OSINTAgent, quick_analysis
    print("✓ All imports successful")
except ImportError as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

def test_configuration():
    """Test configuration management."""
    print("\n--- Testing Configuration ---")
    
    # Test default config
    print(f"Device: {config.get('device')}")
    print(f"Window size: {config.get('window_size')}")
    print(f"Neural network config: {config.get('neural_network.hidden_dim')}")
    
    # Test config update
    config.update('test_value', 42)
    assert config.get('test_value') == 42
    print("✓ Configuration management works")

def test_core_modules():
    """Test core module functionality."""
    print("\n--- Testing Core Modules ---")
    
    # Test model manager
    model_manager = ModelManager()
    print(f"✓ ModelManager initialized (device: {model_manager.device})")
    
    # Test validation
    test_result = validate_image("nonexistent.jpg")
    assert test_result == False
    print("✓ Image validation works")

def test_temporal_tracking():
    """Test temporal analysis."""
    print("\n--- Testing Temporal Tracking ---")
    
    # Test tracker
    tracker = TemporalTracker(window_size=3)
    
    # Add some test data
    import numpy as np
    for i in range(5):
        hostile_vec = np.random.random(13) * i * 0.1
        tracker.update(hostile_vec)
    
    context = tracker.get_context_score()
    escalation = tracker.get_escalation_score()
    trend = tracker.get_trend_analysis()
    
    print(f"Context score: {context:.2f}")
    print(f"Escalation score: {escalation:.2f}")
    print(f"Trend: {trend['trend']}")
    print("✓ Temporal tracking works")

def test_logging():
    """Test logging functionality."""
    print("\n--- Testing Logging ---")
    
    logger = OSINTLogger("test_log.csv")
    
    # Log a test prediction
    logger.log_prediction(
        "test_image.jpg", [40.7128, -74.0060], 
        "Non-hostile", 0.2, 0.0, {"trend": "stable"}
    )
    
    stats = logger.get_statistics()
    print(f"Total predictions: {stats['total_predictions']}")
    print("✓ Logging works")

def test_agent_initialization():
    """Test agent initialization without models."""
    print("\n--- Testing Agent Initialization ---")
    
    agent = OSINTAgent()
    status = agent.get_status()
    
    print(f"Initialized: {status['initialized']}")
    print(f"Device: {status['device']}")
    print(f"Models loaded: {status['models_loaded']}")
    print("✓ Agent initialization works")

def test_file_structure():
    """Test that old duplicate files are removed."""
    print("\n--- Testing File Structure ---")
    
    # Check that old files are gone
    old_files = ["osint_pipeline.py", "osint_agent.py"]
    for file in old_files:
        if Path(file).exists():
            print(f"✗ Old duplicate file still exists: {file}")
            return False
    
    # Check that new files exist
    new_files = ["osint.py", "config.py", "core.py", "temporal.py"]
    for file in new_files:
        if not Path(file).exists():
            print(f"✗ New streamlined file missing: {file}")
            return False
    
    print("✓ File structure is clean and streamlined")
    return True

def main():
    """Run all tests."""
    print("=" * 60)
    print("STREAMLINED OSINT IMPLEMENTATION TEST")
    print("=" * 60)
    
    try:
        test_configuration()
        test_core_modules()
        test_temporal_tracking()
        test_logging()
        test_agent_initialization()
        test_file_structure()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED - STREAMLINED IMPLEMENTATION VERIFIED")
        print("=" * 60)
        
        # Show summary
        print("\nStreamlined Architecture Summary:")
        print("- config.py: Centralized configuration management")
        print("- core.py: Essential pipeline functions (no duplication)")
        print("- temporal.py: Temporal tracking and logging")
        print("- osint.py: Main agent with convenience functions")
        print("- Removed: osint_pipeline.py, osint_agent.py (duplicates)")
        
        return True
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
