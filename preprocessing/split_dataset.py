
from pathlib import Path
import random
import shutil

ROOT = Path(__file__).resolve().parent.parent

SOURCE = ROOT / "dataset" / "processed"
DESTINATION = ROOT / "dataset" / "split"

random.seed(42)

SUPPORTED = {".png", ".jpg", ".jpeg", ".bmp"}
splits = ["train", "validation", "test"]

# Check both datasets
classes = ["malware", "benign"]

for category in classes:
    if not (SOURCE / category).exists():
        print("Dataset folder not found:", SOURCE / category)
        raise SystemExit

# Clear old split folders
for split in splits:
    folder = DESTINATION / split
    if folder.exists():
        shutil.rmtree(folder)

total_counts = {split: 0 for split in splits}

print("=" * 60)
print("VIRUS VISION X - DATASET SPLITTING")
print("=" * 60)

for category in classes:

    category_path = SOURCE / category

    for class_folder in category_path.iterdir():

        if not class_folder.is_dir():
            continue

        images = [
            p for p in class_folder.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED
        ]

        random.shuffle(images)

        n = len(images)

        n_train = int(n * 0.70)
        n_validation = int(n * 0.15)

        groups = {
            "train": images[:n_train],
            "validation": images[n_train:n_train + n_validation],
            "test": images[n_train + n_validation:]
        }

        for split, files in groups.items():

            target = DESTINATION / split / category / class_folder.name
            target.mkdir(parents=True, exist_ok=True)

            for image in files:
                shutil.copy2(image, target / image.name)

            total_counts[split] += len(files)

        print(
            f"{category}/{class_folder.name:25} | "
            f"Train: {len(groups['train']):4} | "
            f"Validation: {len(groups['validation']):4} | "
            f"Test: {len(groups['test']):4}"
        )

print("=" * 60)
print("DATASET SPLITTING COMPLETED!")
print("Train      :", total_counts["train"])
print("Validation :", total_counts["validation"])
print("Test       :", total_counts["test"])
print("Total      :", sum(total_counts.values()))
print("=" * 60)
