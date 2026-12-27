
"""
Prepare AgriEdge AI dataset from LeafScanAI.
Copies 200 randomly selected images per class.
Does not overwrite the existing dataset or trained model.
"""

import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data" / "raw" / "LeafScanAI"
DESTINATION = ROOT / "data" / "leaf_dataset_v2"

MAX_IMAGES = 200
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

CLASS_MAP = {
    "Potato___Early_Blight": "Potato___Early_blight",
    "Potato___Late_Blight": "Potato___Late_blight",
    "Potato___Healthy": "Potato___healthy",

    "Tomato___Bacterial_Spot": "Tomato___Bacterial_spot",
    "Tomato___Early_Blight": "Tomato___Early_blight",
    "Tomato___Late_Blight": "Tomato___Late_blight",
    "Tomato___Healthy": "Tomato___healthy",

    "Rice___Brown_Spot": "Rice___Brown_spot",
    "Rice___Leaf_Blast": "Rice___Leaf_blast",
    "Rice___Healthy": "Rice___Healthy",

    "Wheat___Brown_Rust": "Wheat___Brown_rust",
    "Wheat___Yellow_Rust": "Wheat___Yellow_rust",
    "Wheat___Healthy": "Wheat___Healthy",
}


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Dataset not found: {SOURCE}")

    if DESTINATION.exists() and any(DESTINATION.iterdir()):
        raise SystemExit(
            f"Destination already contains data: {DESTINATION}"
        )

    # Verify every source class before copying anything.
    for source_name in CLASS_MAP:
        folder = SOURCE / source_name
        if not folder.is_dir():
            raise SystemExit(f"Missing source class: {source_name}")

        images = [
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in EXTENSIONS
        ]

        if len(images) < MAX_IMAGES:
            raise SystemExit(
                f"Not enough images in {source_name}: {len(images)}"
            )

    random.seed(42)
    DESTINATION.mkdir(parents=True, exist_ok=True)

    total = 0

    for source_name, target_name in CLASS_MAP.items():
        source_folder = SOURCE / source_name
        target_folder = DESTINATION / target_name
        target_folder.mkdir(parents=True, exist_ok=True)

        images = [
            p for p in source_folder.iterdir()
            if p.is_file() and p.suffix.lower() in EXTENSIONS
        ]

        selected = random.sample(images, MAX_IMAGES)

        for index, image in enumerate(selected, start=1):
            output = target_folder / f"image_{index:04d}{image.suffix.lower()}"
            shutil.copy2(image, output)

        total += len(selected)
        print(f"{target_name}: {len(selected)} images")

    print("\nDataset preparation completed!")
    print(f"Total images: {total}")
    print(f"Dataset location: {DESTINATION}")


if __name__ == "__main__":
    main()
