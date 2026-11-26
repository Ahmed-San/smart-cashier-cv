# Dataset protocol

## Data roles

- `raw/train/`: development images that may be used for training and validation experiments.
- `interim/`: image inventory, annotation manifest, and split reports.
- `processed/`: prepared images and generated split files.
- Private test set: stored separately by the project owner and never copied into training/validation workflows.

## Manifest fields

The inspection script creates a row per image with filename, relative path, image dimensions, mode, file size, and blank annotation fields. Manually assign at least:

- `product_id`: stable ID for a real product/SKU.
- `product_name`: readable product name.
- `capture_group`: identifier for images captured in the same burst/session, where known.
- `notes`: occlusion, blur, glare, front/back view, packaging variant, etc.

Do not infer product identity from filenames alone. Visually verify groups, particularly when two products have similar packaging but different size/flavour/weight.

## Leakage prevention

Do not randomly split adjacent frames from one recording session across train and validation. Keep a capture session/group together where possible. If the objective is generalization to new camera sessions, use session-level validation. Keep the owner's private test set untouched until model selection and thresholds are frozen.

## First data checks

1. Count unique product IDs, not only image files.
2. Check images per product and identify products with too few examples.
3. Review corrupt images and inconsistent labels.
4. Inspect image width/height and product pixel coverage.
5. Review class imbalance and visually similar product pairs.
6. Keep the raw source files unchanged; do preprocessing into `processed/`.
