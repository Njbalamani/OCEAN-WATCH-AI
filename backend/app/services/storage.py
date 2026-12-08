import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app.core.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_DOC_TYPES = {"application/pdf", "text/plain", "text/csv",
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


def ensure_upload_dir() -> Path:
    p = Path(settings.UPLOAD_DIR)
    p.mkdir(parents=True, exist_ok=True)
    (p / "images").mkdir(exist_ok=True)
    (p / "docs").mkdir(exist_ok=True)
    return p


def save_upload(file: UploadFile, kind: str = "images") -> str:
    ensure_upload_dir()
    content_type = file.content_type or ""
    allowed = ALLOWED_IMAGE_TYPES if kind == "images" else (ALLOWED_IMAGE_TYPES | ALLOWED_DOC_TYPES)
    if content_type not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {content_type}")
    ext = os.path.splitext(file.filename or "")[1].lower() or ".bin"
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = Path(settings.UPLOAD_DIR) / kind / safe_name
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    size = 0
    with dest.open("wb") as f:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > max_bytes:
                f.close()
                dest.unlink(missing_ok=True)
                raise HTTPException(status_code=400, detail="File too large")
            f.write(chunk)
    return str(dest).replace("\\", "/")
