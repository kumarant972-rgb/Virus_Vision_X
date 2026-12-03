
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

SOURCE = ROOT / "dataset"
OUTPUT = ROOT / "dataset" / "processed"

IMAGE_SIZE = (224, 224)
SUPPORTED = {".png", ".jpg", ".jpeg", ".bmp"}

categories = ["malware", "benign"]

total_processed = 0 
total_failed = 0

print("=" * 60)
print("VIRUS VISION X - IMAGE PREPROCESSING")
print("=" * 60)

for category in categories:

    category_source = SOURCE / category
    category_output = OUTPUT / category

    if not category_source.exists():
        print("[MISSING]", category_source)
        continue

    for class_folder in category_source.iterdir():

        if not class_folder.is_dir():
            continue

        output_class = category_output / class_folder.name
        output_class.mkdir(parents=True, exist_ok=True)

        count = 0
        failed = 0

        for image_path in class_folder.rglob("*"):

            if not image_path.is_file():
                continue

            if image_path.suffix.lower() not in SUPPORTED:
                continue

            try:
                with Image.open(image_path) as img:

                    img = img.convert("RGB")
                    img = img.resize(
                        IMAGE_SIZE,
                        Image.Resampling.LANCZOS
                    )

                    save_path = output_class / (
                        image_path.stem + ".png"
                    )

                    img.save(save_path)

                count += 1

            except Exception as e:
                failed += 1

                if failed <= 3:
                    print("[ERROR]", image_path.name, e)

        total_processed += count
        total_failed += failed

        print(
            f"{category}/{class_folder.name:25} | "
            f"Processed: {count:5} | Failed: {failed}"
        )

print("=" * 60)
print("TOTAL PROCESSED:", total_processed)
print("TOTAL FAILED:", total_failed)
print("=" * 60)
print("Preprocessing Complete!")
