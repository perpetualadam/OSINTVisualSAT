#!/usr/bin/env python3
# ----------------------------
# STREAMLINED OSINT AGENT
# ----------------------------

"""
Main OSINT Agent - Streamlined and deduplicated implementation.
Manages the complete multi-modal geolocation pipeline.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import numpy as np
import torch

from config import config, ConfigManager
from core import (
    ModelManager, load_image, load_metadata, detect_objects,
    encode_objects, encode_hostility, classify_activity,
    compute_clip_embedding, compute_resnet_embedding,
    MultiModalGeoNet, build_faiss_index, search_candidates
)
from temporal import TemporalTracker, OSINTLogger, validate_image

logger = logging.getLogger(__name__)

class OSINTAgent:
    """
    Streamlined OSINT Agent for multi-modal geolocation analysis.
    
    Features:
    - Multi-modal fusion (Street + Satellite + Objects + Hostility)
    - Temporal behavior tracking with escalation detection
    - Real data validation and enforcement
    - Comprehensive logging and visualization
    - Modular and extensible architecture
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize OSINT Agent."""
        # Load configuration
        if config_path:
            global config
            config = ConfigManager(config_path)
        
        # Initialize components
        self.model_manager = ModelManager()
        self.tracker = TemporalTracker()
        self.logger = OSINTLogger()
        self.geonet = None
        
        # State
        self.initialized = False
        self.sat_index = None
        self.temporal_embeddings = {}
        
        # Setup directories
        self._setup_directories()
        
        logger.info("OSINT Agent initialized")
    
    def _setup_directories(self) -> None:
        """Create necessary directories."""
        dirs = ["street/images", "satellite/sentinel_tiles", "outputs", "logs", "models"]
        for directory in dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def initialize(self) -> bool:
        """Initialize all models and components."""
        try:
            # Initialize models
            if not self.model_manager.init_models():
                return False
            
            # Initialize neural network
            self.geonet = MultiModalGeoNet()
            self.geonet.eval()
            
            self.initialized = True
            logger.info("Agent fully initialized")
            return True
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            return False
    
    def process_image(self, image_path: str, validate_real: bool = True) -> Dict[str, Any]:
        """
        Process image through complete pipeline.
        
        Args:
            image_path: Path to input image
            validate_real: Whether to enforce real data validation
            
        Returns:
            Structured result with coordinates, activity status, and scores
        """
        try:
            # Auto-initialize if needed
            if not self.initialized and config.get('auto_initialize', True):
                if not self.initialize():
                    return {"error": "Initialization failed"}
            
            # Validate input
            if validate_real and not validate_image(image_path):
                return {"error": "Image validation failed"}
            
            # Load and process image
            img = load_image(image_path)
            
            # Compute embeddings
            street_emb = compute_clip_embedding(img, self.model_manager)
            
            # Object detection
            detections = detect_objects(image_path, self.model_manager)
            obj_feat = encode_objects(detections)
            hostile_vec = encode_hostility(detections)
            
            # Temporal analysis
            self.tracker.update(hostile_vec)
            context_score = self.tracker.get_context_score()
            escalation_score = self.tracker.get_escalation_score()
            trend_analysis = self.tracker.get_trend_analysis()
            
            # Activity classification
            activity_status = classify_activity(detections, context_score)
            
            # Geolocation prediction
            coords = self._predict_coordinates(street_emb, obj_feat, hostile_vec)
            
            # Log results
            self.logger.log_prediction(
                image_path, coords, activity_status, 
                context_score, escalation_score, trend_analysis
            )
            
            # Generate annotated image
            self._annotate_image(image_path, detections)
            
            # Return structured result
            return {
                "coordinates": coords,
                "activity_status": activity_status,
                "temporal_context_score": float(context_score),
                "escalation_score": float(escalation_score),
                "trend_analysis": trend_analysis,
                "detections": len(detections),
                "annotated_image": "outputs/annotated_latest.jpg"
            }
            
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "error": str(e),
                "coordinates": [0.0, 0.0],
                "activity_status": "Error"
            }
    
    def _predict_coordinates(self, street_emb: np.ndarray, obj_feat: np.ndarray, 
                           hostile_vec: np.ndarray) -> List[float]:
        """Predict coordinates using multi-modal network."""
        try:
            if self.geonet is None:
                return [0.0, 0.0]
            
            # Convert to tensors
            street_tensor = torch.tensor(street_emb, dtype=torch.float32)
            obj_tensor = torch.tensor(obj_feat, dtype=torch.float32).unsqueeze(0)
            hostile_tensor = torch.tensor(hostile_vec, dtype=torch.float32).unsqueeze(0)
            
            # Dummy satellite embedding (in practice, use FAISS search results)
            sat_tensor = torch.zeros(1, config.get('neural_network.sat_dim', 2048))
            
            with torch.no_grad():
                coords = self.geonet(street_tensor, sat_tensor, obj_tensor, hostile_tensor)
                return coords.squeeze().tolist()
        except Exception as e:
            logger.error(f"Coordinate prediction failed: {e}")
            return [0.0, 0.0]
    
    def _annotate_image(self, image_path: str, detections: List) -> None:
        """Create annotated image with bounding boxes."""
        try:
            import cv2
            
            img = cv2.imread(str(image_path))
            if img is None:
                return
            
            for cls, conf, (x1, y1, x2, y2) in detections:
                color = (0, 0, 255) if cls in config.get('hostile_object_classes', []) else (0, 255, 0)
                cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                cv2.putText(img, f"{cls} {conf:.2f}", (int(x1), int(y1)-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            cv2.imwrite("outputs/annotated_latest.jpg", img)
        except Exception as e:
            logger.error(f"Image annotation failed: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        return {
            "initialized": self.initialized,
            "device": config.get('device'),
            "models_loaded": len(self.model_manager.models) > 0,
            "tracker_history": len(self.tracker.history),
            "total_predictions": len(self.logger.df),
            "config": config.config
        }
    
    def generate_report(self, output_path: str = "osint_report.json") -> bool:
        """Generate comprehensive analysis report."""
        try:
            report = {
                "timestamp": str(pd.Timestamp.now()),
                "system_status": self.get_status(),
                "statistics": self.logger.get_statistics(),
                "trend_analysis": self.tracker.get_trend_analysis()
            }
            
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info(f"Report generated: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return False
    
    def visualize_timeline(self, save_path: str = "outputs/timeline.png") -> None:
        """Generate timeline visualization."""
        self.logger.plot_timeline(save_path=save_path)

# ----------------------------
# CONVENIENCE FUNCTIONS
# ----------------------------
def quick_analysis(image_path: str, config_path: str = None) -> Dict[str, Any]:
    """Quick single-image analysis."""
    agent = OSINTAgent(config_path)
    return agent.process_image(image_path)

def batch_analysis(image_paths: List[str], config_path: str = None) -> List[Dict[str, Any]]:
    """Batch analysis of multiple images."""
    agent = OSINTAgent(config_path)
    return [agent.process_image(path) for path in image_paths]

# ----------------------------
# SERVER/API INTERFACE
# ----------------------------
def create_web_server(host: str = "0.0.0.0", port: int = 8000):
    """Create Flask web server for API access."""
    try:
        from flask import Flask, request, jsonify, render_template_string
        from werkzeug.utils import secure_filename
        import tempfile
        import base64
    except ImportError:
        print("❌ Flask not installed. Run: pip install flask")
        return None

    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

    # Global agent instance
    global_agent = OSINTAgent()

    @app.route('/')
    def index():
        """Simple web interface."""
        return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>OSINT Visual SAT</title></head>
        <body>
            <h1>OSINT Multi-Modal Geolocation</h1>
            <form action="/analyze" method="post" enctype="multipart/form-data">
                <input type="file" name="image" accept="image/*" required>
                <button type="submit">Analyze</button>
            </form>
            <hr>
            <h3>API Endpoints:</h3>
            <ul>
                <li>POST /analyze - Upload image for analysis</li>
                <li>GET /status - System status</li>
                <li>GET /stats - Analysis statistics</li>
            </ul>
        </body>
        </html>
        ''')

    @app.route('/analyze', methods=['POST'])
    def analyze():
        """Analyze uploaded image."""
        try:
            if 'image' not in request.files:
                return jsonify({'error': 'No image provided'}), 400

            file = request.files['image']
            if file.filename == '':
                return jsonify({'error': 'No image selected'}), 400

            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
                file.save(tmp.name)
                result = global_agent.process_image(tmp.name)
                os.unlink(tmp.name)  # Clean up

            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/status')
    def status():
        """Get system status."""
        return jsonify(global_agent.get_status())

    @app.route('/stats')
    def stats():
        """Get analysis statistics."""
        return jsonify(global_agent.logger.get_statistics())

    return app

# ----------------------------
# MAIN EXECUTION
# ----------------------------
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='OSINT Visual SAT Multi-Modal Geolocation')
    parser.add_argument('image_path', nargs='?', help='Path to image for analysis')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--server', action='store_true', help='Run as web server')
    parser.add_argument('--host', default='127.0.0.1', help='Server host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=8000, help='Server port (default: 8000)')
    parser.add_argument('--gpu', action='store_true', help='Force GPU usage')
    parser.add_argument('--mobile', action='store_true', help='Mobile optimization mode')
    parser.add_argument('--batch', nargs='+', help='Batch process multiple images')

    args = parser.parse_args()

    # Server mode
    if args.server:
        print(f"🚀 Starting OSINT server on {args.host}:{args.port}")
        app = create_web_server(args.host, args.port)
        if app:
            app.run(host=args.host, port=args.port, debug=False)
        else:
            sys.exit(1)

    # Batch mode
    elif args.batch:
        print("📦 Batch processing mode")
        results = batch_analysis(args.batch, args.config)
        for i, result in enumerate(results):
            print(f"{args.batch[i]}: {result.get('activity_status', 'Error')}")

    # Single image mode
    elif args.image_path:
        result = quick_analysis(args.image_path, args.config)

        print("\n" + "="*60)
        print("OSINT GEOLOCATION ANALYSIS RESULTS")
        print("="*60)
        print(f"Image: {args.image_path}")
        print(f"Coordinates: {result.get('coordinates', 'N/A')}")
        print(f"Activity Status: {result.get('activity_status', 'N/A')}")
        print(f"Escalation Score: {result.get('escalation_score', 'N/A')}")
        print(f"Detections: {result.get('detections', 'N/A')}")

        if 'error' in result:
            print(f"Error: {result['error']}")

        print("="*60)

    # Help mode
    else:
        parser.print_help()
