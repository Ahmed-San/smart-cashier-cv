from __future__ import annotations

from pathlib import Path

from backend.app.core.config import settings


class ModelNotReadyError(RuntimeError):
    """Raised when no trained inference model is configured."""


class RecognitionService:
    """Inference boundary; the trained model runtime will be connected here.

    Keeping this service behind a small interface lets us compare classifiers and
    embedding-based retrieval in Colab without coupling the web API to one model.
    Uploaded frames are processed in memory and are not written to disk.
    """

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path or settings.model_path

    @property
    def is_ready(self) -> bool:
        # A model file alone is not enough; the runtime must be implemented and loaded.
        return False

    async def predict(self, frame_bytes: bytes) -> dict[str, object]:
        if not frame_bytes:
            raise ValueError("The received camera frame is empty")
        if not self.is_ready:
            raise ModelNotReadyError(
                "The recognition model is not configured yet. Train and integrate a model first."
            )
        raise NotImplementedError("Connect the selected model runtime before enabling predictions")


recognition_service = RecognitionService()
