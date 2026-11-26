from __future__ import annotations

import argparse
import csv
from pathlib import Path

from PIL import Image, UnidentifiedImageError

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
FIELDS = [
    "relative_path",
    "filename",
    "extension",
    "width",
    "height",
    "mode",
    "file_size_bytes",
    "product_id",
    "product_name",
    "capture_group",
    "notes",
]


def inspect_images(input_dir: Path, output_csv: Path) -> tuple[int, int]:
    if not input_dir.exists() or not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")

    files = sorted(
        path for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
    if not files:
        raise RuntimeError(f"No supported image files found in: {input_dir}")

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    valid_count = 0
    invalid_count = 0

    with output_csv.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
        writer.writeheader()

        for image_path in files:
            row: dict[str, object] = {
                "relative_path": image_path.relative_to(input_dir).as_posix(),
                "filename": image_path.name,
                "extension": image_path.suffix.lower(),
                "width": "",
                "height": "",
                "mode": "",
                "file_size_bytes": image_path.stat().st_size,
                "product_id": "",
                "product_name": "",
                "capture_group": "",
                "notes": "",
            }
            try:
                with Image.open(image_path) as image:
                    image.verify()
                with Image.open(image_path) as image:
                    row["width"], row["height"] = image.size
                    row["mode"] = image.mode
                valid_count += 1
            except (UnidentifiedImageError, OSError, ValueError) as exc:
                row["notes"] = f"INVALID_IMAGE: {type(exc).__name__}"
                invalid_count += 1
            writer.writerow(row)

    return valid_count, invalid_count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a CSV inventory of product images; product identity is left blank."
    )
    parser.add_argument("--input", type=Path, default=Path("data/raw/train"))
    parser.add_argument("--output", type=Path, default=Path("data/interim/dataset_manifest.csv"))
    args = parser.parse_args()

    valid, invalid = inspect_images(args.input, args.output)
    print(f"Manifest saved: {args.output}")
    print(f"Valid images: {valid} | Invalid/unreadable images: {invalid}")
    print("Next: fill product_id and product_name manually after verifying each product.")


if __name__ == "__main__":
    main()
