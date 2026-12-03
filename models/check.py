
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
BENIGN_DIR = PROJECT_DIR / "dataset" / "benign"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}

print("=" * 50)
print("VIRUS VISION X - BENIGN DATASET CHECK")
print("=" * 50)

if not BENIGN_DIR.exists():
    print("ERROR: Benign folder not found!")
else:
    images = [
        file for file in BENIGN_DIR.rglob("*")
        if file.is_file() and file.suffix.lower() in EXTENSIONS
    ]

    print("Benign folder:", BENIGN_DIR)
    print("Total benign images:", len(images))

    if len(images) >= 500:
        print("STATUS: Dataset count target reached.")
    else:
        print("STATUS: More benign images are needed.")

print("=" * 50)



