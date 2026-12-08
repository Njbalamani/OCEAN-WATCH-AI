from PIL import Image
from typing import List, Dict, Any
import io

# Real image preprocessing pipeline. Produces a deterministic feature summary
# and candidate labels only when a supported model is available.
# No species identification is fabricated.

try:
    import torch
    from torchvision import models, transforms
    TORCH_AVAILABLE = True
except Exception:
    TORCH_AVAILABLE = False

_MODEL = None
_LABELS = None


def _load_model():
    global _MODEL, _LABELS
    if not TORCH_AVAILABLE:
        return None, None
    if _MODEL is not None:
        return _MODEL, _LABELS
    try:
        weights = models.MobileNet_V3_Small_Weights.DEFAULT
        _MODEL = models.mobilenet_v3_small(weights=weights)
        _MODEL.eval()
        _LABELS = weights.meta.get("categories", [])
        return _MODEL, _LABELS
    except Exception:
        # No weights available in environment
        _MODEL, _LABELS = None, None
        return None, None


def preprocess_image(image_bytes: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    # basic normalization: resize to max 1024 while preserving aspect
    img.thumbnail((1024, 1024))
    return img


def classify_species_image(image_bytes: bytes, top_k: int = 5) -> Dict[str, Any]:
    """
    Returns candidate predictions from a pretrained ImageNet model as a *visual similarity hint only*.
    Marine species identification requires expert verification; outputs are marked unverified.
    If model weights are unavailable, returns a transparent 'model_unavailable' result (no fabricated ID).
    """
    img = preprocess_image(image_bytes)
    model, labels = _load_model()
    if model is None or not labels:
        # Honest fallback: no model available, no species guess.
        return {
            "model_name": "mobilenet_v3_small",
            "model_version": "unavailable",
            "status": "model_unavailable",
            "message": "No pretrained weights available in this environment. No species identification was generated. Provide a marine-tuned model weights file to enable predictions.",
            "predictions": [],
            "top_label": None,
            "top_confidence": None,
            "verification_status": "unverified",
        }
    preprocess = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    tensor = preprocess(img).unsqueeze(0)
    with torch.no_grad():
        outputs = model(tensor)
        probs = torch.nn.functional.softmax(outputs[0], dim=0)
        top_probs, top_idxs = torch.topk(probs, k=min(top_k, len(labels)))
    predictions = []
    for p, idx in zip(top_probs.tolist(), top_idxs.tolist()):
        predictions.append({
            "label": labels[idx],
            "confidence": round(float(p), 4),
            "note": "ImageNet visual similarity candidate; not a confirmed marine species identification."
        })
    return {
        "model_name": "mobilenet_v3_small_imagenet",
        "model_version": "torchvision_default_weights",
        "status": "ok",
        "message": "Candidates are unverified visual-similarity outputs. Expert verification required.",
        "predictions": predictions,
        "top_label": predictions[0]["label"] if predictions else None,
        "top_confidence": predictions[0]["confidence"] if predictions else None,
        "verification_status": "unverified",
    }
