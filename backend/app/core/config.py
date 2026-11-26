from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _csv_values(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Smart Cashier CV")
    database_path: Path = Path(
        os.getenv("DATABASE_PATH", str(PROJECT_ROOT / "data" / "smart_cashier.db"))
    )
    model_path: Path = Path(
        os.getenv("MODEL_PATH", str(PROJECT_ROOT / "models" / "product_embedding_model.onnx"))
    )
    max_frame_bytes: int = int(os.getenv("MAX_FRAME_BYTES", "5242880"))
    cors_origins: tuple[str, ...] = _csv_values(
        os.getenv(
            "CORS_ORIGINS",
            "http://127.0.0.1:5500,http://localhost:5500",
        )
    )


settings = Settings()
