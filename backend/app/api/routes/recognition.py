from __future__ import annotations

from io import BytesIO

from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, File, HTTPException, UploadFile, status

from backend.app.core.config import settings
from backend.app.services.recognition_service import ModelNotReadyError, recognition_service

router = APIRouter(prefix="/recognition", tags=["recognition"])
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.get("/status")
def recognition_status() -> dict[str, object]:
    return {
        "ready": recognition_service.is_ready,
        "model_path_configured": recognition_service.model_path.exists(),
        "message": "Model integration is pending" if not recognition_service.is_ready else "Ready",
    }


@router.post("/predict")
async def predict_from_live_frame(frame: UploadFile = File(...)) -> dict[str, object]:
    """Process one ephemeral frame sampled from the browser's live camera stream."""
    if frame.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Frame must be JPEG, PNG, or WebP",
        )

    frame_bytes = await frame.read(settings.max_frame_bytes + 1)
    if len(frame_bytes) > settings.max_frame_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Frame is larger than the configured upload limit",
        )

    if not frame_bytes:
        raise HTTPException(status_code=400, detail="The received camera frame is empty")
    try:
        with Image.open(BytesIO(frame_bytes)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=400, detail="The uploaded frame is not a valid image")

    try:
        return await recognition_service.predict(frame_bytes)
    except ModelNotReadyError as exc:
        raise HTTPException(status_code=503, detail={"code": "model_not_ready", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        await frame.close()
