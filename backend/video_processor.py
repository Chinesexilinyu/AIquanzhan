
import cv2
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import json
import base64


class VideoProcessor:
    def __init__(self):
        pass
    
    def extract_basic_info(self, video_path: Path) -> Dict[str, Any]:
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        
        return {
            "fps": round(fps, 2),
            "duration": round(duration, 2),
            "total_frames": total_frames,
            "resolution": f"{width}x{height}",
            "width": width,
            "height": height
        }
    
    def extract_key_frames(self, video_path: Path, num_frames: int = 10) -> List[str]:
        cap = cv2.VideoCapture(str(video_path))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        frames_base64 = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                _, buffer = cv2.imencode('.jpg', frame)
                frame_b64 = base64.b64encode(buffer).decode('utf-8')
                frames_base64.append(f"data:image/jpeg;base64,{frame_b64}")
        
        cap.release()
        return frames_base64
    
    def detect_shot_changes(self, video_path: Path, threshold: float = 30.0) -> List[float]:
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        prev_hist = None
        shot_times = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            
            if prev_hist is not None:
                diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
                if (1 - diff) * 100 > threshold:
                    shot_times.append(frame_count / fps)
            
            prev_hist = hist
            frame_count += 1
        
        cap.release()
        return shot_times
    
    def process_sample_video(self, video_path: Path) -> Dict[str, Any]:
        basic_info = self.extract_basic_info(video_path)
        key_frames = self.extract_key_frames(video_path)
        shot_changes = self.detect_shot_changes(video_path)
        
        return {
            "basic_info": basic_info,
            "key_frames": key_frames,
            "shot_changes": shot_changes,
            "estimated_script": {
                "hook_suggestion": f"0-{min(3.0, basic_info['duration'] * 0.2)}s",
                "body_suggestion": f"{min(3.0, basic_info['duration'] * 0.2)}-{max(basic_info['duration'] * 0.8, 3.0)}s",
                "cta_suggestion": f"{max(basic_info['duration'] * 0.8, 3.0)}-{basic_info['duration']}s"
            }
        }
