# ----------------------------
# TEMPORAL ANALYSIS MODULE
# ----------------------------

"""
Temporal behavior tracking and escalation analysis.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

from config import config, HOSTILE_OBJECT_CLASSES

logger = logging.getLogger(__name__)

# ----------------------------
# TEMPORAL BEHAVIOR TRACKER
# ----------------------------
class TemporalTracker:
    """Streamlined temporal behavior tracking."""
    
    def __init__(self, window_size: Optional[int] = None):
        self.window_size = window_size or config.get('window_size', 5)
        self.history = []
        logger.info(f"Initialized temporal tracker (window: {self.window_size})")

    def update(self, hostile_vec: np.ndarray) -> None:
        """Update with new hostility vector."""
        self.history.append(hostile_vec.copy())
        if len(self.history) > self.window_size:
            self.history.pop(0)

    def get_context_score(self) -> float:
        """Get temporal context score."""
        if not self.history:
            return 0.0
        stacked = np.stack(self.history)
        return float(stacked[:, :len(HOSTILE_OBJECT_CLASSES)].sum())

    def get_escalation_score(self) -> float:
        """Get escalation trend score."""
        if len(self.history) < 2:
            return 0.0
        first = self.history[0][:len(HOSTILE_OBJECT_CLASSES)].sum()
        last = self.history[-1][:len(HOSTILE_OBJECT_CLASSES)].sum()
        return float(last - first)

    def get_trend_analysis(self) -> Dict[str, Any]:
        """Get comprehensive trend analysis."""
        escalation = self.get_escalation_score()
        context = self.get_context_score()
        
        if len(self.history) < 2:
            trend = "insufficient_data"
        elif escalation > 1.0:
            trend = "escalating"
        elif escalation < -1.0:
            trend = "de-escalating"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "escalation": escalation,
            "context": context,
            "history_length": len(self.history)
        }

# ----------------------------
# LOGGING AND VISUALIZATION
# ----------------------------
class OSINTLogger:
    """Streamlined logging and visualization."""
    
    def __init__(self, log_file: Optional[str] = None):
        self.log_file = log_file or config.get('log_file', 'hostility_log.csv')
        self.df = self._load_or_create_log()
    
    def _load_or_create_log(self) -> pd.DataFrame:
        """Load existing log or create new one."""
        try:
            df = pd.read_csv(self.log_file)
            logger.info(f"Loaded existing log: {self.log_file}")
        except FileNotFoundError:
            df = pd.DataFrame(columns=[
                "timestamp", "image", "lat", "lon", "activity_status", 
                "temporal_context_score", "escalation_score", "trend_analysis"
            ])
            logger.info(f"Created new log: {self.log_file}")
        return df
    
    def log_prediction(self, image_path: str, coords: List[float], 
                      activity_status: str, context_score: float, 
                      escalation_score: float, trend_analysis: Dict = None) -> None:
        """Log prediction with timestamp."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "image": str(image_path),
            "lat": float(coords[0]) if len(coords) > 0 else 0.0,
            "lon": float(coords[1]) if len(coords) > 1 else 0.0,
            "activity_status": activity_status,
            "temporal_context_score": float(context_score),
            "escalation_score": float(escalation_score),
            "trend_analysis": json.dumps(trend_analysis or {})
        }
        
        self.df = pd.concat([self.df, pd.DataFrame([entry])], ignore_index=True)
        self.df.to_csv(self.log_file, index=False)
        
        logger.info(f"Logged: {activity_status} at ({entry['lat']:.4f}, {entry['lon']:.4f})")
    
    def plot_timeline(self, last_n: int = 50, save_path: Optional[str] = None) -> None:
        """Generate timeline visualization."""
        if len(self.df) == 0:
            logger.warning("No data to plot")
            return
        
        df_plot = self.df.tail(last_n)
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 8))
        
        # Timeline
        timestamps = pd.to_datetime(df_plot['timestamp'])
        ax1.plot(timestamps, df_plot['temporal_context_score'], 
                'r-o', label="Context Score", linewidth=2)
        ax1.plot(timestamps, df_plot['escalation_score'], 
                'b-x', label="Escalation Score", linewidth=2)
        ax1.set_title("Hostility Timeline Analysis")
        ax1.set_ylabel("Score")
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Activity distribution
        status_counts = df_plot['activity_status'].value_counts()
        colors = {'Hostile': 'red', 'Suspicious': 'orange', 'Non-hostile': 'green'}
        ax2.bar(status_counts.index, status_counts.values, 
               color=[colors.get(x, 'gray') for x in status_counts.index])
        ax2.set_title("Activity Status Distribution")
        ax2.set_ylabel("Count")
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Timeline saved: {save_path}")
        else:
            plt.show()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics."""
        if len(self.df) == 0:
            return {"message": "No data available"}
        
        return {
            "total_predictions": len(self.df),
            "activity_distribution": self.df['activity_status'].value_counts().to_dict(),
            "avg_escalation": float(self.df['escalation_score'].mean()),
            "max_escalation": float(self.df['escalation_score'].max()),
            "recent_trend": self.df.tail(10)['activity_status'].mode().iloc[0] if len(self.df) >= 10 else "insufficient_data"
        }

# ----------------------------
# VALIDATION
# ----------------------------
def validate_image(image_path: str) -> bool:
    """Validate image for real data enforcement."""
    try:
        from pathlib import Path
        
        path = Path(image_path)
        if not path.exists():
            return False
        
        # Basic validation
        file_size = path.stat().st_size
        min_size = config.get('validation.min_file_size', 1000)
        
        if file_size < min_size:
            logger.warning(f"Image too small: {file_size} bytes")
            return False
        
        # Format validation
        allowed_formats = config.get('validation.allowed_formats', ['.jpg', '.jpeg', '.png'])
        if path.suffix.lower() not in allowed_formats:
            logger.warning(f"Invalid format: {path.suffix}")
            return False
        
        return True
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        return False
