# AI / Model Documentation - OceanWatch AI

## Principles
- No fabricated identifications. All AI outputs are stored with `verification_status='unverified'` by default.
- Every prediction stores: model name/version, input image path, predictions JSON, top label/confidence, creator, timestamp.
- Expert verification is required before any species record is treated as confirmed.

## Species image classification (`app/ai/species_classifier.py`)
- **Pipeline**: load image -> RGB convert -> resize/thumbnail -> (if available) MobileNetV3 Small (torchvision ImageNet weights) preprocess -> softmax top-k.
- **Output**: list of candidate labels with confidence. Labeled as *visual-similarity candidates*, not confirmed marine IDs.
- **When weights unavailable**: returns `status=model_unavailable` and **no predictions** (no guessing).
- **Production recommendation**: fine-tune on a marine dataset (e.g., FishNet / iNaturalist marine subset / Reef Life Survey imagery) and version the weights. Document dataset license and class mapping.

## Debris / marine waste detection (`app/ai/debris_detector.py`)
- **Pipeline**: decode image (OpenCV) -> HSV color segmentation for man-made/debris-like hues -> morphology cleanup -> contour extraction -> bounding boxes + heuristic score.
- **Output**: `debris_candidate` detections with bbox and `heuristic_score_not_model_probability` (explicitly not a model probability).
- **Limitations**: heuristic; false positives/negatives expected; not a trained detector.
- **Production recommendation**: plug a trained detector (YOLOv8/YOLOv10 or Detectron2) trained on marine debris datasets (e.g., TACO, MARIDA-derived debris annotations, DeepPlastic). Replace `_detect_heuristic` with model inference while keeping the same response schema.

## Verification workflow
1. User uploads image -> API runs pipeline -> stores result (unverified).
2. Scientist/admin reviews candidates/detections in UI.
3. Scientist/admin sets status to `verified`/`rejected` (and may link to a species record).
4. Audit log records the action.
