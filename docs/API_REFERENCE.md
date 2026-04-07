# 📡 OSINT Visual SAT - API Reference

Complete API documentation for the OSINT Visual SAT multi-modal geolocation pipeline.

---

## 🚀 **Quick Start**

### **Start the Server**
```bash
python osint.py --server --host 0.0.0.0 --port 8000
```

### **Test Connection**
```bash
curl http://localhost:8000/health
```

---

## 🐍 **Python API**

### **OSINTAgent Class**

#### **Constructor**
```python
from osint import OSINTAgent

agent = OSINTAgent(config_path="config.json")
```

**Parameters:**
- `config_path` (str, optional): Path to configuration file. Default: "config.json"

#### **Methods**

##### **initialize()**
```python
success = agent.initialize()
```
Initialize all models and components.

**Returns:**
- `bool`: True if initialization successful, False otherwise

**Example:**
```python
agent = OSINTAgent()
if agent.initialize():
    print("Agent ready for processing")
else:
    print("Initialization failed")
```

##### **process_image()**
```python
result = agent.process_image(image_path)
```
Process a single image and return analysis results.

**Parameters:**
- `image_path` (str): Path to image file

**Returns:**
- `Dict[str, Any]`: Analysis results

**Example:**
```python
result = agent.process_image("street_image.jpg")
print(f"Coordinates: {result['coordinates']}")
print(f"Activity: {result['activity_status']}")
```

**Response Format:**
```python
{
    "coordinates": [40.7128, -74.0060],           # [latitude, longitude]
    "activity_status": "Non-hostile",             # Non-hostile/Suspicious/Hostile
    "temporal_context_score": 0.85,              # 0.0-1.0
    "escalation_score": 0.15,                    # 0.0-1.0
    "detections": ["person", "car", "building"], # Detected objects
    "confidence": 0.92,                          # Overall confidence
    "processing_time": 2.34,                     # Seconds
    "timestamp": "2025-09-26T20:33:42Z"          # ISO format
}
```

##### **get_status()**
```python
status = agent.get_status()
```
Get current agent status and statistics.

**Returns:**
- `Dict[str, Any]`: Status information

**Example:**
```python
status = agent.get_status()
print(f"Models loaded: {status['models_loaded']}")
print(f"Total predictions: {status['total_predictions']}")
```

**Response Format:**
```python
{
    "initialized": True,
    "models_loaded": True,
    "device": "cuda",
    "total_predictions": 42,
    "tracker_history": 15,
    "config": {
        "device": "cuda",
        "batch_size": 4,
        "confidence_threshold": 0.5
    }
}
```

##### **get_stats()**
```python
stats = agent.get_stats()
```
Get detailed processing statistics.

**Returns:**
- `Dict[str, Any]`: Detailed statistics

**Example:**
```python
stats = agent.get_stats()
print(f"Average processing time: {stats['avg_processing_time']:.2f}s")
```

### **Convenience Functions**

#### **quick_analysis()**
```python
from osint import quick_analysis

result = quick_analysis(image_path)
```
Quick single-image analysis with default settings.

**Parameters:**
- `image_path` (str): Path to image file

**Returns:**
- `Dict[str, Any]`: Analysis results (same format as `process_image`)

**Example:**
```python
result = quick_analysis("test_image.jpg")
if result.get('error'):
    print(f"Error: {result['error']}")
else:
    print(f"Location: {result['coordinates']}")
```

#### **batch_analysis()**
```python
from osint import batch_analysis

results = batch_analysis(image_paths)
```
Process multiple images in batch.

**Parameters:**
- `image_paths` (List[str]): List of image file paths

**Returns:**
- `List[Dict[str, Any]]`: List of analysis results

**Example:**
```python
images = ["img1.jpg", "img2.jpg", "img3.jpg"]
results = batch_analysis(images)

for img, result in zip(images, results):
    if not result.get('error'):
        print(f"{img}: {result['coordinates']}")
```

#### **create_web_server()**
```python
from osint import create_web_server

app = create_web_server(host="127.0.0.1", port=8000)
```
Create Flask web server for API access.

**Parameters:**
- `host` (str, optional): Server host. Default: "127.0.0.1"
- `port` (int, optional): Server port. Default: 8000

**Returns:**
- `Flask`: Flask application instance

**Example:**
```python
app = create_web_server("0.0.0.0", 8080)
if app:
    app.run(debug=True)
```

---

## 🌐 **REST API**

### **Base URL**
```
http://localhost:8000
```

### **Authentication**
Currently no authentication required. For production deployments, consider adding API keys or OAuth.

### **Content Types**
- **Request**: `multipart/form-data` for file uploads, `application/json` for JSON data
- **Response**: `application/json`

### **Error Handling**
All endpoints return consistent error format:
```json
{
    "error": "Error description",
    "code": "ERROR_CODE",
    "timestamp": "2025-09-26T20:33:42Z"
}
```

---

## 📋 **Endpoints**

### **POST /analyze**
Upload and analyze an image.

#### **Request**
```bash
curl -X POST \
  -F "image=@image.jpg" \
  http://localhost:8000/analyze
```

**Parameters:**
- `image` (file): Image file (JPEG, PNG)
- `config` (json, optional): Custom configuration

#### **Response**
```json
{
    "coordinates": [40.7128, -74.0060],
    "activity_status": "Non-hostile",
    "temporal_context_score": 0.85,
    "escalation_score": 0.15,
    "detections": ["person", "car", "building"],
    "confidence": 0.92,
    "processing_time": 2.34,
    "timestamp": "2025-09-26T20:33:42Z"
}
```

#### **Status Codes**
- `200`: Success
- `400`: Bad request (invalid file, missing parameters)
- `413`: File too large
- `415`: Unsupported media type
- `500`: Internal server error

#### **Examples**

**Python:**
```python
import requests

with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/analyze',
        files={'image': f}
    )
    result = response.json()
    print(result['coordinates'])
```

**JavaScript:**
```javascript
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch('http://localhost:8000/analyze', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data.coordinates));
```

**cURL:**
```bash
curl -X POST \
  -F "image=@street_view.jpg" \
  -H "Accept: application/json" \
  http://localhost:8000/analyze
```

### **GET /status**
Get system status and health information.

#### **Request**
```bash
curl http://localhost:8000/status
```

#### **Response**
```json
{
    "initialized": true,
    "models_loaded": true,
    "device": "cuda",
    "total_predictions": 156,
    "tracker_history": 42,
    "uptime": "2h 15m 30s",
    "memory_usage": "1.2GB",
    "gpu_usage": "45%",
    "config": {
        "device": "cuda",
        "batch_size": 4,
        "confidence_threshold": 0.5,
        "k_neighbors": 5
    }
}
```

#### **Status Codes**
- `200`: Success
- `503`: Service unavailable (not initialized)

### **GET /stats**
Get detailed processing statistics.

#### **Request**
```bash
curl http://localhost:8000/stats
```

#### **Response**
```json
{
    "total_requests": 1247,
    "successful_predictions": 1203,
    "failed_predictions": 44,
    "success_rate": 0.965,
    "average_processing_time": 2.1,
    "min_processing_time": 0.8,
    "max_processing_time": 15.2,
    "activity_distribution": {
        "Non-hostile": 856,
        "Suspicious": 284,
        "Hostile": 63
    },
    "detection_counts": {
        "person": 892,
        "car": 634,
        "building": 1156,
        "tree": 445
    },
    "temporal_stats": {
        "escalation_events": 12,
        "average_escalation_score": 0.23
    },
    "system_stats": {
        "memory_usage": "1.2GB",
        "gpu_usage": "45%",
        "cpu_usage": "23%",
        "disk_usage": "15.6GB"
    }
}
```

### **GET /health**
Health check endpoint for load balancers and monitoring.

#### **Request**
```bash
curl http://localhost:8000/health
```

#### **Response**
```json
{
    "status": "healthy",
    "timestamp": "2025-09-26T20:33:42Z",
    "version": "1.0.0",
    "uptime": "2h 15m 30s"
}
```

#### **Status Codes**
- `200`: Healthy
- `503`: Unhealthy

### **GET /metrics**
Prometheus-compatible metrics endpoint.

#### **Request**
```bash
curl http://localhost:8000/metrics
```

#### **Response**
```
# HELP osint_requests_total Total number of requests
# TYPE osint_requests_total counter
osint_requests_total 1247

# HELP osint_processing_time_seconds Processing time in seconds
# TYPE osint_processing_time_seconds histogram
osint_processing_time_seconds_bucket{le="1.0"} 234
osint_processing_time_seconds_bucket{le="2.0"} 567
osint_processing_time_seconds_bucket{le="5.0"} 1156
osint_processing_time_seconds_bucket{le="+Inf"} 1247

# HELP osint_predictions_total Total number of predictions
# TYPE osint_predictions_total counter
osint_predictions_total{status="success"} 1203
osint_predictions_total{status="error"} 44
```

### **POST /batch**
Process multiple images in a single request.

#### **Request**
```bash
curl -X POST \
  -F "images=@img1.jpg" \
  -F "images=@img2.jpg" \
  -F "images=@img3.jpg" \
  http://localhost:8000/batch
```

#### **Response**
```json
{
    "results": [
        {
            "filename": "img1.jpg",
            "coordinates": [40.7128, -74.0060],
            "activity_status": "Non-hostile",
            "processing_time": 2.1
        },
        {
            "filename": "img2.jpg",
            "coordinates": [34.0522, -118.2437],
            "activity_status": "Suspicious",
            "processing_time": 2.3
        },
        {
            "filename": "img3.jpg",
            "error": "Invalid image format",
            "processing_time": 0.1
        }
    ],
    "total_processing_time": 4.5,
    "successful_count": 2,
    "failed_count": 1
}
```

### **GET /config**
Get current configuration.

#### **Request**
```bash
curl http://localhost:8000/config
```

#### **Response**
```json
{
    "device": "cuda",
    "batch_size": 4,
    "confidence_threshold": 0.5,
    "k_neighbors": 5,
    "window_size": 5,
    "neural_network": {
        "hidden_dim": 256,
        "dropout": 0.2
    },
    "validation": {
        "enforce_real_data": true,
        "allowed_formats": [".jpg", ".jpeg", ".png"],
        "min_file_size": 1000
    }
}
```

### **PUT /config**
Update configuration (requires restart).

#### **Request**
```bash
curl -X PUT \
  -H "Content-Type: application/json" \
  -d '{"batch_size": 8, "confidence_threshold": 0.7}' \
  http://localhost:8000/config
```

#### **Response**
```json
{
    "message": "Configuration updated successfully",
    "restart_required": true,
    "updated_fields": ["batch_size", "confidence_threshold"]
}
```

---

## 🔧 **Configuration**

### **Request Configuration**
You can override default configuration per request:

```bash
curl -X POST \
  -F "image=@image.jpg" \
  -F 'config={"confidence_threshold": 0.8, "k_neighbors": 10}' \
  http://localhost:8000/analyze
```

### **Global Configuration**
Update global configuration via environment variables:

```bash
export OSINT_DEVICE=cuda
export OSINT_BATCH_SIZE=8
export OSINT_CONFIDENCE_THRESHOLD=0.7
python osint.py --server
```

---

## 📊 **Response Codes**

### **Success Codes**
- `200 OK`: Request successful
- `201 Created`: Resource created successfully

### **Client Error Codes**
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Access denied
- `404 Not Found`: Endpoint not found
- `413 Payload Too Large`: File size exceeds limit
- `415 Unsupported Media Type`: Invalid file format
- `429 Too Many Requests`: Rate limit exceeded

### **Server Error Codes**
- `500 Internal Server Error`: Server processing error
- `503 Service Unavailable`: Service not initialized
- `507 Insufficient Storage`: Disk space full

---

## 🔒 **Security**

### **Input Validation**
- File size limits (configurable, default 50MB)
- File format validation (JPEG, PNG only)
- Image content validation
- Path traversal protection

### **Rate Limiting**
```bash
# Enable rate limiting
export OSINT_RATE_LIMIT=100  # requests per minute
python osint.py --server
```

### **CORS Configuration**
```python
from flask_cors import CORS
from osint import create_web_server

app = create_web_server()
CORS(app, origins=['https://yourdomain.com'])
```

### **API Keys (Custom Implementation)**
```python
from functools import wraps
from flask import request, jsonify

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != 'your-secret-key':
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function
```

---

## 📈 **Performance**

### **Optimization Tips**

#### **Batch Processing**
Process multiple images in a single request for better throughput:
```bash
curl -X POST \
  -F "images=@img1.jpg" \
  -F "images=@img2.jpg" \
  -F "images=@img3.jpg" \
  http://localhost:8000/batch
```

#### **GPU Acceleration**
Enable GPU for faster processing:
```bash
export OSINT_DEVICE=cuda
python osint.py --server --gpu
```

#### **Caching**
Enable Redis caching for repeated requests:
```bash
docker-compose -f cloud/docker-compose.yml --profile cache up
```

### **Benchmarking**
```bash
# Simple benchmark
time curl -X POST -F "image=@test.jpg" http://localhost:8000/analyze

# Load testing with Apache Bench
ab -n 100 -c 10 -p test.jpg -T multipart/form-data http://localhost:8000/analyze
```

---

## 🐛 **Debugging**

### **Enable Debug Mode**
```bash
python osint.py --server --debug --log-level DEBUG
```

### **Verbose Logging**
```python
import logging
logging.basicConfig(level=logging.DEBUG)

from osint import OSINTAgent
agent = OSINTAgent()
```

### **Error Tracing**
```bash
# Check server logs
tail -f logs/osint.log

# Check system logs
journalctl -u osint -f
```

---

## 📚 **Examples**

### **Complete Python Example**
```python
#!/usr/bin/env python3
"""
Complete example of using OSINT Visual SAT API
"""

import requests
import json
import time
from pathlib import Path

class OSINTClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze_image(self, image_path):
        """Analyze a single image"""
        with open(image_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/analyze",
                files={'image': f}
            )
        return response.json()
    
    def batch_analyze(self, image_paths):
        """Analyze multiple images"""
        files = [('images', open(path, 'rb')) for path in image_paths]
        try:
            response = requests.post(
                f"{self.base_url}/batch",
                files=files
            )
            return response.json()
        finally:
            for _, f in files:
                f.close()
    
    def get_status(self):
        """Get system status"""
        response = requests.get(f"{self.base_url}/status")
        return response.json()
    
    def health_check(self):
        """Check if service is healthy"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False

# Usage example
if __name__ == "__main__":
    client = OSINTClient()
    
    # Health check
    if not client.health_check():
        print("Service is not available")
        exit(1)
    
    # Single image analysis
    result = client.analyze_image("test_image.jpg")
    print(f"Coordinates: {result['coordinates']}")
    print(f"Activity: {result['activity_status']}")
    
    # Batch analysis
    images = ["img1.jpg", "img2.jpg", "img3.jpg"]
    batch_results = client.batch_analyze(images)
    
    for result in batch_results['results']:
        if 'error' not in result:
            print(f"{result['filename']}: {result['coordinates']}")
    
    # System status
    status = client.get_status()
    print(f"Total predictions: {status['total_predictions']}")
```

### **JavaScript/Node.js Example**
```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

class OSINTClient {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
    }
    
    async analyzeImage(imagePath) {
        const form = new FormData();
        form.append('image', fs.createReadStream(imagePath));
        
        try {
            const response = await axios.post(`${this.baseURL}/analyze`, form, {
                headers: form.getHeaders()
            });
            return response.data;
        } catch (error) {
            throw new Error(`Analysis failed: ${error.message}`);
        }
    }
    
    async getStatus() {
        const response = await axios.get(`${this.baseURL}/status`);
        return response.data;
    }
    
    async healthCheck() {
        try {
            const response = await axios.get(`${this.baseURL}/health`, {
                timeout: 5000
            });
            return response.status === 200;
        } catch {
            return false;
        }
    }
}

// Usage
(async () => {
    const client = new OSINTClient();
    
    if (!(await client.healthCheck())) {
        console.log('Service is not available');
        process.exit(1);
    }
    
    try {
        const result = await client.analyzeImage('test_image.jpg');
        console.log(`Coordinates: ${result.coordinates}`);
        console.log(`Activity: ${result.activity_status}`);
    } catch (error) {
        console.error('Error:', error.message);
    }
})();
```

---

## 📞 **Support**

### **API Issues**
1. Check service status: `curl http://localhost:8000/health`
2. Review logs: `tail -f logs/osint.log`
3. Test with simple request: `curl http://localhost:8000/status`

### **Performance Issues**
1. Monitor system resources: `htop`, `nvidia-smi`
2. Check processing times in `/stats` endpoint
3. Consider GPU acceleration or batch processing

### **Integration Help**
- **Examples**: See `examples/` directory
- **GitHub Issues**: [Report API issues](https://github.com/your-repo/OSINTVisualSAT/issues)
- **Documentation**: [Full documentation](README.md)

---

**🚀 Ready to integrate OSINT Visual SAT into your application? Start with the health check endpoint and explore from there!**
