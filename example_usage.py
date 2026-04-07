#!/usr/bin/env python3
"""
Example usage of the streamlined OSINT Agent.
Demonstrates all major functionalities including inference, logging, and visualization.
"""

import json
import logging
from pathlib import Path
from osint import OSINTAgent, quick_analysis, batch_analysis

logger = logging.getLogger(__name__)

def create_sample_metadata():
    """Create sample metadata CSV for demonstration."""
    import pandas as pd
    
    # Create sample metadata
    sample_data = {
        'filename': ['street_001.jpg', 'street_002.jpg', 'street_003.jpg'],
        'lat': [40.7128, 34.0522, 41.8781],
        'lon': [-74.0060, -118.2437, -87.6298],
        'timestamp': ['2023-01-15', '2023-02-20', '2023-03-10']
    }
    
    df = pd.DataFrame(sample_data)
    df.to_csv('metadata.csv', index=False)
    logger.info("Created sample metadata.csv")

def demonstrate_agent_capabilities():
    """Demonstrate the streamlined OSINT Agent capabilities."""

    print("=" * 60)
    print("STREAMLINED OSINT MULTI-MODAL GEOLOCATION AGENT")
    print("=" * 60)

    # Initialize agent
    print("\n1. Initializing OSINT Agent...")
    agent = OSINTAgent(config_path="config.json")

    # Check system status
    print("\n2. System Status:")
    status = agent.get_status()
    for key, value in status.items():
        print(f"   {key}: {value}")

    # Initialize models
    print("\n3. Initializing Models...")
    if agent.initialize():
        print("   ✓ Models initialized successfully")
    else:
        print("   ✗ Model initialization failed")
        return
    
    # Create sample data
    print("\n4. Creating Sample Data...")
    create_sample_metadata()
    print("   ✓ Sample metadata created")
    
    # Demonstrate inference
    print("\n5. Inference Demonstration:")
    test_image_path = "test_image.jpg"

    if Path(test_image_path).exists():
        print(f"   Processing image: {test_image_path}")
        result = agent.process_image(test_image_path)

        print("   Results:")
        print(f"   - Coordinates: {result.get('coordinates', 'N/A')}")
        print(f"   - Activity Status: {result.get('activity_status', 'N/A')}")
        print(f"   - Context Score: {result.get('temporal_context_score', 'N/A')}")
        print(f"   - Escalation Score: {result.get('escalation_score', 'N/A')}")
        print(f"   - Detections: {result.get('detections', 'N/A')}")
    else:
        print(f"   ⚠ Test image not found: {test_image_path}")
        print("   Simulating with dummy data...")

        # Log dummy result for demonstration
        agent.logger.log_prediction(
            "dummy_image.jpg", [40.7128, -74.0060], "Non-hostile", 0.2, 0.0
        )
        print("   ✓ Dummy result logged")
    
    # Generate statistics
    print("\n6. Statistics:")
    stats = agent.logger.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")

    # Generate report
    print("\n7. Generating Report...")
    if agent.generate_report("outputs/osint_report.json"):
        print("   ✓ Report generated: outputs/osint_report.json")
    else:
        print("   ✗ Report generation failed")

    # Visualization
    print("\n8. Visualization:")
    try:
        agent.visualize_timeline("outputs/timeline.png")
        print("   ✓ Timeline saved: outputs/timeline.png")
    except Exception as e:
        print(f"   ⚠ Visualization failed: {e}")

    print("\n" + "=" * 60)
    print("STREAMLINED DEMONSTRATION COMPLETED")
    print("=" * 60)

def demonstrate_api_usage():
    """Demonstrate programmatic API usage."""
    
    print("\n" + "=" * 60)
    print("API USAGE DEMONSTRATION")
    print("=" * 60)
    
    # Initialize agent
    agent = OSINTAgent()
    
    # Example: Process multiple images
    test_images = ["image1.jpg", "image2.jpg", "image3.jpg"]
    results = []
    
    print("\nProcessing multiple images:")
    for img_path in test_images:
        if Path(img_path).exists():
            result = agent.process_image(img_path)
            results.append(result)
            print(f"   {img_path}: {result.get('activity_status', 'Error')}")
        else:
            print(f"   {img_path}: Not found")
    
    # Example: Batch analysis
    print("\nBatch Analysis Results:")
    if results:
        hostile_count = sum(1 for r in results if r.get('activity_status') == 'Hostile')
        suspicious_count = sum(1 for r in results if r.get('activity_status') == 'Suspicious')
        benign_count = sum(1 for r in results if r.get('activity_status') == 'Non-hostile')
        
        print(f"   Hostile: {hostile_count}")
        print(f"   Suspicious: {suspicious_count}")
        print(f"   Non-hostile: {benign_count}")
    else:
        print("   No results to analyze")
    
    # Example: Real-time monitoring simulation
    print("\nReal-time Monitoring Simulation:")
    print("   (In practice, this would process images from a live feed)")
    
    # Simulate temporal behavior tracking
    import numpy as np
    for i in range(5):
        # Simulate hostility vector
        hostile_vec = np.random.random(13) * (i * 0.1)  # Gradual escalation
        agent.tracker.update(hostile_vec)
        
        escalation = agent.tracker.compute_escalation()
        context = agent.tracker.compute_context_score()
        
        print(f"   Time {i+1}: Escalation={escalation:.2f}, Context={context:.2f}")
    
    trend_analysis = agent.tracker.get_trend_analysis()
    print(f"   Final Trend: {trend_analysis['trend']}")

if __name__ == "__main__":
    try:
        demonstrate_agent_capabilities()
        demonstrate_api_usage()
    except KeyboardInterrupt:
        print("\nDemonstration interrupted by user")
    except Exception as e:
        logger.error(f"Demonstration failed: {e}")
        print(f"Error: {e}")
