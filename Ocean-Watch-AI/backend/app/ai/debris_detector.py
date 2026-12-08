import cv2
import numpy as np
from typing import Dict, Any, List

# Real, deterministic image-processing pipeline for marine debris *candidate* detection.
# Uses color/texture heuristics to flag likely man-made debris regions (plastics/foam/fragments).
# This is NOT a substitute for a trained detector. Outputs are unverified and must be reviewed.
# The pipeline is structured so a YOLO/Detectron2 model can be plugged into `detect_with_model()`.


def _detect_heuristic(image_bgr: np.ndarray) -> List[Dict[str, Any]]:
    h, w = image_bgr.shape[:2]
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    # Heuristic masks: bright/saturated man-made colors often seen in marine plastic/debris
    masks = []
    # high-sat colors (plastic items)
    masks.append(cv2.inRange(hsv, (0, 60, 60), (25, 255, 255)))    # orange/red
    masks.append(cv2.inRange(hsv, (25, 60, 60), (45, 255, 255)))   # yellow
    masks.append(cv2.inRange(hsv, (90, 40, 40), (130, 255, 255)))  # blue
    masks.append(cv2.inRange(hsv, (40, 40, 40), (85, 255, 255)))   # green
    # white/foam
    masks.append(cv2.inRange(hsv, (0, 0, 180), (180, 60, 255)))
    mask = masks[0]
    for m in masks[1:]:
        mask = cv2.bitwise_or(mask, m)

    # remove small noise, merge regions
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    detections = []
    min_area = max(500, (h * w) * 0.001)  # filter tiny specks
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        # confidence is a heuristic score based on area ratio and contour solidity (NOT a model probability)
        hull = cv2.convexHull(cnt)
        hull_area = cv2.contourArea(hull) or 1.0
        solidity = float(area / hull_area)
        area_ratio = float(area / (h * w))
        score = min(0.95, 0.35 + 2.0 * area_ratio + 0.2 * solidity)
        detections.append({
            "label": "debris_candidate",
            "confidence": round(score, 4),
            "confidence_type": "heuristic_score_not_model_probability",
            "bbox": [int(x), int(y), int(bw), int(bh)],
            "area_px": int(area),
        })
    # sort by score desc, cap
    detections.sort(key=lambda d: d["confidence"], reverse=True)
    return detections[:25]


def detect_debris(image_bytes: bytes) -> Dict[str, Any]:
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return {
            "model_name": "opencv_heuristic_debris_v1",
            "model_version": "1.0",
            "status": "error",
            "message": "Could not decode image.",
            "detections": [],
            "detection_count": 0,
        }
    detections = _detect_heuristic(img)
    return {
        "model_name": "opencv_heuristic_debris_v1",
        "model_version": "1.0",
        "status": "ok",
        "message": "Heuristic debris candidates detected from color/contour analysis. NOT a trained-model confirmation. Expert review required. For production, plug a trained YOLOv8/Detectron2 marine-debris model into this pipeline.",
        "detections": detections,
        "detection_count": len(detections),
        "verification_status": "unverified",
    }
