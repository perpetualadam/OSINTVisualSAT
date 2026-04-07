# ----------------------------
# OSINT CORE MODULES
# ----------------------------

"""
Core functionality for OSINT multi-modal geolocation pipeline.
Streamlined and deduplicated implementation.
"""

import torch
import torch.nn as nn
import numpy as np
import cv2
import faiss
from ultralytics import YOLO
from pathlib import Path
from transformers import CLIPProcessor, CLIPModel
from torchvision import models, transforms
import PIL.Image as Image
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple, Optional, Any
import logging

from config import config, OBJECT_CLASSES, HOSTILE_OBJECT_CLASSES, BENIGN_OBJECT_CLASSES

logger = logging.getLogger(__name__)

# ----------------------------
# DATA HANDLING
# ----------------------------
def load_image(path: str) -> Image.Image:
    """Load and validate image."""
    if not Path(path).exists():
        raise FileNotFoundError(f"Image not found: {path}")
    return Image.open(path).convert("RGB")

def load_metadata(csv_path: str, img_dir: str) -> pd.DataFrame:
    """Load image metadata."""
    if not Path(csv_path).exists():
        logger.warning(f"Metadata CSV not found: {csv_path}")
        return pd.DataFrame(columns=['filename', 'lat', 'lon', 'image_path'])
    
    df = pd.read_csv(csv_path)
    df['image_path'] = df['filename'].apply(lambda f: str(Path(img_dir)/f))
    return df

# ----------------------------
# MODEL INITIALIZATION
# ----------------------------
class ModelManager:
    """Centralized model management."""
    
    def __init__(self):
        self.models = {}
        self.device = config.get('device')
    
    def init_models(self) -> bool:
        """Initialize all models."""
        try:
            # CLIP
            self.models['clip'] = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(self.device)
            self.models['clip_processor'] = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
            
            # ResNet
            self.models['resnet'] = models.resnet50(pretrained=True).to(self.device)
            self.models['resnet'].eval()
            self.models['resnet_transform'] = transforms.Compose([
                transforms.Resize((224,224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225])
            ])
            
            # YOLO
            self.models['yolo'] = YOLO("yolov8n.pt")
            
            logger.info("All models initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Model initialization failed: {e}")
            return False
    
    def get_model(self, name: str):
        """Get model by name."""
        return self.models.get(name)

# ----------------------------
# EMBEDDINGS
# ----------------------------
def compute_clip_embedding(img: Image.Image, model_manager: ModelManager) -> np.ndarray:
    """Compute CLIP embedding."""
    model = model_manager.get_model('clip')
    processor = model_manager.get_model('clip_processor')
    
    inputs = processor(images=img, return_tensors="pt").to(model_manager.device)
    with torch.no_grad():
        emb = model.get_image_features(**inputs)
    return emb.cpu().numpy()

def compute_resnet_embedding(img: Image.Image, model_manager: ModelManager) -> np.ndarray:
    """Compute ResNet embedding."""
    model = model_manager.get_model('resnet')
    transform = model_manager.get_model('resnet_transform')
    
    img_t = transform(img).unsqueeze(0).to(model_manager.device)
    with torch.no_grad():
        emb = model(img_t)
    return emb.cpu().numpy()

# ----------------------------
# OBJECT DETECTION
# ----------------------------
def detect_objects(img_path: str, model_manager: ModelManager) -> List[Tuple[str, float, Tuple]]:
    """Detect objects using YOLO."""
    model = model_manager.get_model('yolo')
    conf_threshold = config.get('confidence_threshold', 0.5)
    
    try:
        results = model(img_path)
        detections = []
        for r in results:
            if r.boxes is not None:
                for obj in r.boxes.data.tolist():
                    x1, y1, x2, y2, conf, cls = obj
                    if conf >= conf_threshold:
                        class_name = model.names[int(cls)]
                        detections.append((class_name, conf, (x1, y1, x2, y2)))
        return detections
    except Exception as e:
        logger.error(f"Object detection failed: {e}")
        return []

def encode_objects(detections: List[Tuple]) -> np.ndarray:
    """Encode object detections into feature vector."""
    vec = np.zeros(len(OBJECT_CLASSES))
    for cls, conf, _ in detections:
        if cls in OBJECT_CLASSES:
            idx = OBJECT_CLASSES.index(cls)
            vec[idx] += conf
    return vec

def encode_hostility(detections: List[Tuple]) -> np.ndarray:
    """Encode hostility features."""
    vec = np.zeros(len(HOSTILE_OBJECT_CLASSES) + len(BENIGN_OBJECT_CLASSES))
    for cls, conf, _ in detections:
        if cls in HOSTILE_OBJECT_CLASSES:
            idx = HOSTILE_OBJECT_CLASSES.index(cls)
            vec[idx] += conf * 2
        elif cls in BENIGN_OBJECT_CLASSES:
            idx = len(HOSTILE_OBJECT_CLASSES) + BENIGN_OBJECT_CLASSES.index(cls)
            vec[idx] += conf
    return vec

def classify_activity(detections: List[Tuple], context_score: float = 0) -> str:
    """Classify activity level."""
    hostile_score = sum(conf * 2 for cls, conf, _ in detections if cls in HOSTILE_OBJECT_CLASSES)
    benign_score = sum(conf for cls, conf, _ in detections if cls in BENIGN_OBJECT_CLASSES)
    hostile_score += context_score
    
    if hostile_score > benign_score * 2:
        return "Hostile"
    elif hostile_score > benign_score:
        return "Suspicious"
    else:
        return "Non-hostile"

# ----------------------------
# NEURAL NETWORK
# ----------------------------
class MultiModalGeoNet(nn.Module):
    """Streamlined multi-modal geolocation network."""
    
    def __init__(self):
        super().__init__()
        nn_config = config.get('neural_network')
        
        self.street_fc = nn.Sequential(
            nn.Linear(nn_config['street_dim'], nn_config['hidden_dim']), 
            nn.ReLU()
        )
        self.sat_fc = nn.Sequential(
            nn.Linear(nn_config['sat_dim'], nn_config['hidden_dim']), 
            nn.ReLU()
        )
        self.obj_fc = nn.Sequential(
            nn.Linear(nn_config['obj_dim'], nn_config['hidden_dim']), 
            nn.ReLU()
        )
        self.hostile_fc = nn.Sequential(
            nn.Linear(nn_config['hostile_dim'], nn_config['hidden_dim']), 
            nn.ReLU()
        )
        
        self.fusion_fc = nn.Sequential(
            nn.Linear(nn_config['hidden_dim'] * 4, nn_config['hidden_dim']),
            nn.ReLU(),
            nn.Dropout(nn_config['dropout']),
            nn.Linear(nn_config['hidden_dim'], 2)  # lat, lon
        )

    def forward(self, street_emb, sat_emb, obj_feat, hostile_feat):
        """Forward pass."""
        street_feat = self.street_fc(street_emb)
        sat_feat = self.sat_fc(sat_emb)
        obj_feat = self.obj_fc(obj_feat)
        hostile_feat = self.hostile_fc(hostile_feat)
        
        fused = torch.cat([street_feat, sat_feat, obj_feat, hostile_feat], dim=1)
        return self.fusion_fc(fused)

# ----------------------------
# FAISS INDEXING
# ----------------------------
def build_faiss_index(embeddings: np.ndarray) -> Optional[faiss.Index]:
    """Build FAISS index."""
    if embeddings.size == 0:
        return None
    
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings.astype(np.float32))
    return index

def search_candidates(index: faiss.Index, query: np.ndarray, k: int = None) -> np.ndarray:
    """Search for similar candidates."""
    if index is None:
        return np.array([])
    
    k = k or config.get('k_neighbors', 5)
    D, I = index.search(query.astype(np.float32), k)
    return I[0]
